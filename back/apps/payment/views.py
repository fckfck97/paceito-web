import stripe
from decimal import Decimal
from django.conf import settings
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cart.models import Cart, CartItem
from apps.cart.seat_manager import taken_seats
from apps.orders.models import Order, OrderItem, Countries, TicketCheckIn
from apps.product.models import Product
from apps.user.utils.push import send_push
from apps.user.models import Notification

from django.core.mail import send_mail
from django.db import transaction
from decimal import ROUND_HALF_UP, InvalidOperation
import uuid
import logging

logger = logging.getLogger(__name__)

# Validar que la clave de Stripe esté configurada
if not settings.STRIPE_SECRET_KEY:
    logger.critical("STRIPE_SECRET_KEY no está configurada en las variables de entorno")
else:
    stripe.api_key = settings.STRIPE_SECRET_KEY
    logger.info("Stripe API key configurada correctamente")

CURRENCY = "COP"
TAX_RATE = Decimal("0.00")  # Sin impuestos para reservas de viajes
DEFAULT_CITY = "Barranquilla"
DEFAULT_STATE = "Atlántico"
DEFAULT_POSTAL = "000000"


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _format_money(value: Decimal) -> str:
    # Para COP no hay centavos - retornar entero sin decimales
    return format(int(_quantize(value)), "d")


def _calculate_total(cart_items):
    """Calcula el total de la reserva basado en los pasajeros/asientos"""
    total = Decimal("0.00")

    for cart_item in cart_items:
        count = Decimal(cart_item.count)  # número de pasajeros/asientos
        unit_price = Decimal(cart_item.product.price)  # precio por asiento
        total += unit_price * count

    return total


def _resolve_pickup_location(user, data):
    """
    Resuelve el punto de encuentro usando la información enviada por la app
    y, si hace falta, se apoya en la ruta del carrito. Nunca forzamos al usuario
    a ingresar una dirección física completa.
    """
    profile = getattr(user, "social_profile", None)
    cart_item = (
        CartItem.objects.filter(cart__user=user)
        .select_related("product")
        .order_by("-created_at")
        .first()
    )
    product = getattr(cart_item, "product", None)

    def _clean(value, fallback=""):
        if value is None:
            return fallback
        text = str(value).strip()
        return text or fallback

    country_default = (
        getattr(profile, "country", "")
        or Order._meta.get_field("country_region").default
        or Countries.Colombia
    )
    city = _clean(
        data.get("city"),
        getattr(profile, "city", "")
        or getattr(product, "city", "")
        or DEFAULT_CITY,
    )
    state_province_region = _clean(
        data.get("state_province_region"),
        getattr(profile, "department", "")
        or getattr(product, "city", "")
        or DEFAULT_STATE,
    )
    pickup_point = _clean(
        data.get("address_line_1"),
        getattr(profile, "address_line", "")
        or getattr(product, "boarding_point", "")
        or f"Check-in Paceito {city}",
    )
    instructions = _clean(
        data.get("address_line_2")
        or data.get("pickup_notes")
        or getattr(profile, "location", ""),
        "",
    )
    postal_zip_code = _clean(
        data.get("postal_zip_code"),
        getattr(profile, "postal_code", "") or DEFAULT_POSTAL,
    )
    country_region = _clean(data.get("country_region"), country_default)

    if not pickup_point:
        pickup_point = f"Punto Paceito {city or DEFAULT_CITY}"
    if not city:
        city = DEFAULT_CITY

    return {
        "address_line_1": pickup_point,
        "address_line_2": instructions,
        "city": city,
        "state_province_region": state_province_region or DEFAULT_STATE,
        "postal_zip_code": postal_zip_code or DEFAULT_POSTAL,
        "country_region": country_region or Countries.Colombia,
    }


def _get_cart_with_items(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    cart_items = CartItem.objects.filter(cart=cart).select_related("product")
    return cart, cart_items


class CheckoutSummaryView(APIView):
    """
    GET /api/payment/checkout/summary/
    Devuelve el total de la reserva de viaje.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user

        try:
            cart, cart_items = _get_cart_with_items(user)

            if not cart_items.exists():
                return Response(
                    {"error": "Necesitas seleccionar asientos para tu reserva"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            for cart_item in cart_items:
                product = cart_item.product  # Representa la ruta/viaje
                if not Product.objects.filter(id=product.id).exists():
                    return Response(
                        {"error": "La ruta seleccionada ya no está disponible"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                if int(cart_item.count) > int(getattr(product, "stock", 0)):
                    return Response(
                        {"error": f"No hay suficientes asientos disponibles en {product.name}"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            total_amount = _calculate_total(cart_items)
            estimated_tax = _quantize(total_amount * TAX_RATE)
            final_total = _quantize(total_amount + estimated_tax)

            return Response(
                {
                    "currency": CURRENCY,
                    "subtotal": _format_money(total_amount),
                    "total_amount": _format_money(final_total),
                    "estimated_tax": _format_money(estimated_tax),
                },
                status=status.HTTP_200_OK,
            )

        except InvalidOperation:
            return Response(
                {"error": "Error al calcular el total de la reserva"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Checkout summary error: {e}")
            return Response(
                {"error": "Ocurrió un error al obtener la información de la reserva"},
                status=status.HTTP_400_BAD_REQUEST,
            )


class PaymentSheetView(APIView):
    """
    POST /api/payment/checkout/payment-sheet/
    Body: { amount, checkout }
    Crea un Payment Intent en Stripe para usar con Payment Sheet nativo.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # Validar que Stripe esté configurado
        if not settings.STRIPE_SECRET_KEY:
            logger.error("STRIPE_SECRET_KEY no configurada")
            return Response(
                {"error": "Stripe no está configurado correctamente en el servidor"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        
        user = request.user
        data = request.data

        amount = data.get("amount")
        checkout = data.get("checkout", {})

        # Validar monto
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                return Response(
                    {"error": "El monto debe ser mayor a 0"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        except (ValueError, InvalidOperation):
            return Response(
                {"error": "Monto inválido"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Validar datos de contacto
        full_name = checkout.get("full_name", "").strip()
        telephone = checkout.get("telephone_number", "").strip()

        if not full_name or not telephone:
            return Response(
                {"error": "Datos de contacto incompletos"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Para COP: Stripe maneja centavos internamente aunque COP no los usa en la práctica
        # Multiplicar por 100 porque Stripe divide por 100 automáticamente
        # Ejemplo: 66080 pesos → enviamos 6608000 → Stripe muestra $66,080.00 COP
        amount_in_cents = int(amount_decimal * 100)

        # Validar monto mínimo de Stripe para COP (~2000 pesos = 200000 centavos)
        if amount_in_cents < 200000:
            return Response(
                {"error": "El monto mínimo es de $2,000 COP"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Crear customer en Stripe
            customer = stripe.Customer.create(
                name=full_name,
                phone=telephone,
                address={
                    "line1": checkout.get("address_line_1", ""),
                    "line2": checkout.get("address_line_2", ""),
                    "city": checkout.get("city", ""),
                    "state": checkout.get("state_province_region", ""),
                    "postal_code": checkout.get("postal_zip_code", "000000"),
                    "country": checkout.get("country_region", "CO"),
                },
                metadata={
                    "user_id": str(user.id),
                    "notes": checkout.get("pickup_notes", ""),
                },
            )

            # Crear Ephemeral Key
            ephemeral_key = stripe.EphemeralKey.create(
                customer=customer.id,
                stripe_version="2025-11-17.clover",
            )

            # Crear Payment Intent
            payment_intent = stripe.PaymentIntent.create(
                amount=amount_in_cents,
                currency="cop",
                customer=customer.id,
                automatic_payment_methods={"enabled": True},
                metadata={
                    "user_id": str(user.id),
                    "checkout_data": str(checkout),
                },
                description=f"Reserva Paceito - {full_name}",
            )

            return Response(
                {
                    "paymentIntent": payment_intent.client_secret,
                    "ephemeralKey": ephemeral_key.secret,
                    "customer": customer.id,
                    "publishableKey": settings.STRIPE_PUBLISHABLE_KEY,
                },
                status=status.HTTP_200_OK,
            )

        except stripe.error.StripeError as exc:
            logger.error(f"Error creando Payment Intent: {exc}")
            return Response(
                {"error": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class StripeIntentView(APIView):
    """
    POST /api/payment/checkout/stripe-intent/
    Body: { amount, currency, items, checkout }
    Crea una PaymentIntent en Stripe para la reserva del viaje.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user
        payload = request.data

        amount = Decimal(str(payload.get("amount", "0")))
        raw_currency = payload.get("currency", CURRENCY)
        currency = (raw_currency or CURRENCY).lower()
        items = payload.get("items", [])
        checkout_data = payload.get("checkout") or {}
        pickup_notes = checkout_data.get("pickup_notes", "")

        telephone_number = (
            str(checkout_data.get("telephone_number") or "").strip()
            or getattr(user, "phone", "")
        )
        if not telephone_number:
            return Response(
                {"error": "Debes proporcionar un teléfono de contacto"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        full_name = (
            str(checkout_data.get("full_name") or "").strip()
            or user.get_full_name()
            or user.email
        )

        try:
            pickup_data = _resolve_pickup_location(
                user,
                {
                    **checkout_data,
                    "pickup_notes": pickup_notes,
                },
            )
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if amount <= 0:
            return Response({"detail": "Monto inválido"}, status=400)

        # Recalcular el total en el backend usando items del carrito
        try:
            cart, cart_items = _get_cart_with_items(user)
            if not cart_items.exists():
                return Response(
                    {"error": "Carrito vacío"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            for cart_item in cart_items:
                product = cart_item.product
                if not Product.objects.filter(id=product.id).exists():
                    return Response(
                        {"error": "La ruta seleccionada ya no está disponible"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                if int(cart_item.count) > int(getattr(product, "stock", 0)):
                    return Response(
                        {"error": f"No hay suficientes asientos en {product.name}"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            total_amount = _calculate_total(cart_items)
            estimated_tax = _quantize(total_amount * TAX_RATE)
            final_total = _quantize(total_amount + estimated_tax)
            
            # Para COP: Stripe maneja centavos internamente
            # Multiplicar por 100 para todas las monedas (Stripe divide internamente)
            if currency == 'cop':
                amount_in_minor = int(final_total * 100)
            else:
                amount_in_minor = int(final_total * 100)
            
            # Validar monto mínimo de Stripe para COP (2000 pesos = 200000 centavos)
            if currency == 'cop' and amount_in_minor < 200000:
                return Response(
                    {"error": "El monto mínimo es de $2,000 COP"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        except Exception as e:
            logger.error(f"Error recalculando total: {e}")
            return Response(
                {"detail": "Error al recalcular el monto"}, 
                status=400
            )

        try:
            intent = stripe.PaymentIntent.create(
                amount=amount_in_minor,
                currency=currency,
                automatic_payment_methods={"enabled": True},
                metadata={
                    "user_id": str(user.id),
                    "items": ",".join([str(i.get("product_id")) for i in items]),
                    "full_name": full_name,
                    "phone": telephone_number,
                    "pickup_point": pickup_data["address_line_1"],
                    "city": pickup_data["city"],
                    "state": pickup_data["state_province_region"],
                    "postal_code": pickup_data["postal_zip_code"],
                    "country": pickup_data["country_region"],
                    "notes": pickup_notes,
                },
                description=f"Reserva de viaje Paceito - {full_name}",
            )
        except stripe.error.StripeError as exc:
            logger.error(f"Stripe error: {exc}")
            return Response({"detail": str(exc)}, status=400)

        summary_payload = {
            "currency": (raw_currency or CURRENCY).upper(),
            "subtotal": _format_money(total_amount),
            "total_amount": _format_money(final_total),
            "estimated_tax": _format_money(estimated_tax),
        }

        return Response(
            {
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "summary": summary_payload,
            },
            status=status.HTTP_200_OK,
        )


class CheckoutCompleteView(APIView):
    """
    POST /api/payment/checkout/complete/
    Body: { payment_method, stripe_payment_intent_id, full_name, telephone_number,
            address_line_1, city, state_province_region, postal_zip_code, 
            country_region, pickup_notes }
    Valida la PaymentIntent en Stripe y crea la reserva del viaje.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user
        data = request.data

        payment_method = data.get("payment_method", "card")
        stripe_payment_intent_id = data.get("stripe_payment_intent_id")
        
        if payment_method not in ("card", "cash"):
            payment_method = "card"

        if payment_method == "card" and not stripe_payment_intent_id:
            return Response(
                {"error": "Falta la PaymentIntent de Stripe"}, 
                status=400
            )

        # Validar PaymentIntent en Stripe
        if payment_method == "card":
            try:
                intent = stripe.PaymentIntent.retrieve(stripe_payment_intent_id)
                if intent.status != "succeeded":
                    return Response(
                        {"error": "El pago no ha sido completado en Stripe"}, 
                        status=400
                    )
            except stripe.error.StripeError as exc:
                logger.error(f"Error validando PaymentIntent: {exc}")
                return Response({"error": str(exc)}, status=400)

        pickup_notes = data.get("pickup_notes", "")
        full_name = data.get("full_name") or user.get_full_name() or user.email
        telephone_number = data.get("telephone_number")

        if not telephone_number:
            return Response(
                {"error": "Debes proporcionar un teléfono de contacto"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart, cart_items = _get_cart_with_items(user)

        if not cart_items.exists():
            return Response(
                {"error": "Necesitas seleccionar asientos para tu reserva"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        for cart_item in cart_items:
            product = cart_item.product
            if not Product.objects.filter(id=product.id).exists():
                return Response(
                    {"error": "La ruta seleccionada ya no está disponible"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if not cart_item.departure_date or not cart_item.departure_time:
                return Response(
                    {
                        "error": "La ruta seleccionada no tiene un horario asignado. Actualiza tu selección e inténtalo de nuevo."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            seats = cart_item.seat_numbers or []
            if len(seats) != cart_item.count:
                return Response(
                    {
                        "error": "Debes seleccionar los puestos exactos que vas a reservar."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            passenger_map = cart_item.passenger_names or {}
            missing_passenger = [
                seat for seat in seats if not str(passenger_map.get(str(seat), "")).strip()
            ]
            if missing_passenger:
                return Response(
                    {
                        "error": "Debes registrar el nombre de cada pasajero antes de pagar.",
                        "seats": missing_passenger,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            blocked = taken_seats(
                product=product,
                departure_date=cart_item.departure_date,
                departure_time=cart_item.departure_time,
                exclude_cart_item=cart_item,
            )
            conflicts = [seat for seat in seats if seat in blocked]
            if conflicts:
                return Response(
                    {
                        "error": "Algunos puestos ya no están disponibles. Por favor actualiza tu selección.",
                        "seats": conflicts,
                    },
                    status=status.HTTP_409_CONFLICT,
                )

        total_amount = _calculate_total(cart_items)

        try:
            estimated_tax = _quantize(total_amount * TAX_RATE)
            final_total = _quantize(total_amount + estimated_tax)
        except InvalidOperation:
            return Response(
                {"error": "Error al calcular el total de la reserva"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            pickup_data = _resolve_pickup_location(
                user,
                {
                    **data,
                    "pickup_notes": pickup_notes,
                },
            )
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        # Calcular datos de shipping desde los cart_items
        first_item = cart_items.first()
        shipping_info = {
            'shipping_name': first_item.product.name if first_item else 'Viaje Paceito',
            'shipping_time': f"{first_item.departure_time or 'Por definir'}" if first_item else 'Por definir',
            'shipping_price': total_amount,
        }

        try:
            with transaction.atomic():
                order_instance = Order.objects.create(
                    user=user,
                    transaction_id=uuid.uuid4(),
                    amount=final_total,
                    full_name=full_name,
                    address_line_1=pickup_data["address_line_1"],
                    address_line_2=pickup_data.get("address_line_2", ""),
                    city=pickup_data["city"],
                    state_province_region=pickup_data["state_province_region"],
                    postal_zip_code=pickup_data["postal_zip_code"],
                    country_region=pickup_data["country_region"],
                    telephone_number=telephone_number,
                    shipping_name=shipping_info['shipping_name'],
                    shipping_time=shipping_info['shipping_time'],
                    shipping_price=shipping_info['shipping_price'],
                )

                for cart_item in cart_items:
                    product = cart_item.product
                    seat_numbers = list(cart_item.seat_numbers or [])
                    passenger_map = {
                        str(key): str(value).strip()
                        for key, value in (cart_item.passenger_names or {}).items()
                    }
                    order_item = OrderItem.objects.create(
                        product=product,
                        order=order_instance,
                        name=product.name,
                        price=Decimal(product.price),
                        count=cart_item.count,
                        departure_date=cart_item.departure_date,
                        departure_time=cart_item.departure_time,
                        seat_numbers=seat_numbers,
                        seat_passengers=passenger_map,
                    )
                    TicketCheckIn.objects.create(
                        order_item=order_item,
                        seat_numbers=seat_numbers,
                        seat_count=len(seat_numbers) or cart_item.count,
                        seat_passengers=passenger_map,
                        generated_by=user,
                    )

                CartItem.objects.filter(cart=cart).delete()
                Cart.objects.filter(pk=cart.pk).update(total_items=0)

                # Notificar al usuario de la reserva confirmada
                try:
                    Notification.objects.create(
                        user=user,
                        title="¡Reserva confirmada! 🚌",
                        body=f"Tu reserva #{order_instance.transaction_id} ha sido confirmada. Te avisaremos antes del viaje.",
                        data={
                            "type": "trip_reserved",
                            "order_id": str(order_instance.id),
                            "transaction_id": str(order_instance.transaction_id),
                            "amount": str(final_total),
                        },
                    )
                    send_push(
                        title="¡Reserva confirmada! 🚌",
                        body=f"Tu viaje ha sido reservado. Total: ${final_total:,.0f}",
                        data={
                            "type": "trip_reserved",
                            "order_id": str(order_instance.id),
                            "transaction_id": str(order_instance.transaction_id),
                        },
                        user=user,
                    )
                except Exception as e:
                    logger.warning(f"Error enviando notificación al usuario: {e}")

        except Exception as exc:
            logger.error(f"Error processing payment: {exc}")
            return Response(
                {"error": "No pudimos completar tu reserva. Intenta nuevamente."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Enviar email de confirmación
        try:
            send_mail(
                "Confirmación de tu Reserva - Paceito",
                f"Hola {full_name},\n\n¡Tu reserva ha sido confirmada!\n\n"
                f"Te enviaremos una notificación 15 minutos antes de que inicie tu viaje.\n\n"
                f"Punto de recogida: {pickup_data['address_line_1']}, {pickup_data['city']}\n\n"
                f"Puedes revisar los detalles desde tu cuenta.\n\nEquipo Paceito",
                "no-reply@paceito.com",
                [user.email],
                fail_silently=True,
            )
        except Exception as exc:
            logger.warning(f"Email send error: {exc}")

        return Response(
            {
                "order_id": str(order_instance.id),
                "status": "confirmed",
                "transaction_id": str(order_instance.transaction_id),
                "amount": _format_money(final_total),
                "message": "Tu reserva ha sido confirmada exitosamente",
            },
            status=status.HTTP_201_CREATED,
        )
