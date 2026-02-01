import logging
import re
from datetime import datetime, time, timedelta
from typing import Optional
from zoneinfo import ZoneInfo

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from decimal import Decimal

from django.http import Http404

from .models import Order, OrderItem, TicketCheckIn
from .serializers import OrderSerializer, TicketCheckInSerializer
from apps.utils.pagination import MediumSetPagination
from apps.user.utils.push import send_push
from apps.user.models import Notification
from django.utils import timezone

logger = logging.getLogger(__name__)

STATUS_PUSH_MESSAGES = {
    Order.OrderStatus.pending: (
        "Viaje reservado 🚌",
        "Tu viaje ha sido reservado. Te notificaremos 15 minutos antes de la salida.",
    ),
    Order.OrderStatus.in_progress: (
        "¡Tu viaje ha iniciado! 🚦",
        "El conductor ha iniciado el recorrido. ¡Buen viaje!",
    ),
    Order.OrderStatus.completed: (
        "Viaje completado ✅",
        "¡Gracias por viajar con nosotros! Esperamos verte pronto.",
    ),
    Order.OrderStatus.cancelled: (
        "Viaje cancelado ❌",
        "Tu viaje fue cancelado. Si tienes dudas, contáctanos.",
    ),
}


def _user_is_validator(user):
    return getattr(user, "rol", None) == "validator"


def _user_is_driver(user):
    return getattr(user, "rol", None) == "driver"


def _user_is_vendor_in_order(user, order: Order):
    if not user or not user.is_authenticated:
        return False
    return OrderItem.objects.filter(order=order, product__vendor=user).exists()


def _can_issue_tickets(user, order: Order):
    if not user or not user.is_authenticated:
        return False
    if user.is_staff or user.is_superuser or _user_is_validator(user):
        return True
    return _user_is_vendor_in_order(user, order)


def _can_validate_ticket(user, order: Order):
    if not user or not user.is_authenticated:
        return False
    if user.is_staff or user.is_superuser:
        return True
    if _user_is_validator(user) or _user_is_driver(user):
        return True
    return _user_is_vendor_in_order(user, order)


def _get_timezone_for_item(order_item: OrderItem):
    tz_name = getattr(getattr(order_item, "product", None), "timezone", None)
    if tz_name:
        try:
            return ZoneInfo(tz_name)
        except Exception:
            pass
    return timezone.get_current_timezone()


def _parse_departure_time(value: Optional[str]):
    if not value:
        return None
    match = re.match(r"^\s*(\d{1,2})(?::(\d{2}))?\s*(AM|PM)?\s*$", value, re.I)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    meridiem = match.group(3)
    if meridiem:
        meridiem = meridiem.upper()
        if meridiem == "PM" and hour < 12:
            hour += 12
        if meridiem == "AM" and hour == 12:
            hour = 0
    if hour > 23 or minute > 59:
        return None
    return time(hour, minute)


def _get_departure_datetime(order_item: OrderItem):
    if not order_item.departure_date:
        return None
    tz = _get_timezone_for_item(order_item)
    parsed_time = _parse_departure_time(order_item.departure_time or "")
    if not parsed_time:
        return datetime.combine(order_item.departure_date, time.min).replace(tzinfo=tz)
    return datetime.combine(order_item.departure_date, parsed_time).replace(tzinfo=tz)


def _get_ticket_expiration_datetime(order_item: OrderItem):
    trip_end_time = getattr(getattr(order_item, "order", None), "trip_end_time", None)
    if trip_end_time:
        if timezone.is_naive(trip_end_time):
            return timezone.make_aware(trip_end_time, timezone.get_current_timezone())
        return trip_end_time

    order = getattr(order_item, "order", None)

    if not order_item.departure_date:
        order_date = getattr(order, "date_issued", None)
        if order_date:
            if timezone.is_naive(order_date):
                order_date = timezone.make_aware(order_date, timezone.get_current_timezone())
            return order_date + timedelta(days=1)
        return None

    tz = _get_timezone_for_item(order_item)
    if not order_item.departure_time:
        return datetime.combine(order_item.departure_date, time.max).replace(tzinfo=tz)

    departure_dt = _get_departure_datetime(order_item)
    if not departure_dt:
        return None

    duration = getattr(getattr(order_item, "product", None), "duration_minutes", None) or 60
    return departure_dt + timedelta(minutes=duration)


def _is_ticket_expired(checkin: TicketCheckIn, now):
    if checkin.status == TicketCheckIn.STATUS_VALIDATED:
        return False
    order_item = checkin.order_item
    if not order_item:
        return False
    expiration = _get_ticket_expiration_datetime(order_item)
    if not expiration:
        return False

    tz = _get_timezone_for_item(order_item)
    now_local = now.astimezone(tz) if timezone.is_aware(now) else timezone.make_aware(now, tz)
    expiration_local = (
        expiration.astimezone(tz)
        if timezone.is_aware(expiration)
        else timezone.make_aware(expiration, tz)
    )

    return now_local > expiration_local


def _get_order_completion_deadline(order: Order, order_items, checkins, now):
    if order.trip_end_time:
        trip_end = order.trip_end_time
        if timezone.is_naive(trip_end):
            return timezone.make_aware(trip_end, timezone.get_current_timezone())
        return trip_end

    deadlines = []
    for item in order_items:
        end_time = _get_ticket_expiration_datetime(item)
        if end_time:
            deadlines.append(end_time)

    if not deadlines:
        for checkin in checkins:
            if not checkin.validated_at:
                continue
            duration = getattr(getattr(checkin.order_item, "product", None), "duration_minutes", None) or 60
            validated_at = checkin.validated_at
            if timezone.is_naive(validated_at):
                validated_at = timezone.make_aware(validated_at, timezone.get_current_timezone())
            deadlines.append(validated_at + timedelta(minutes=duration))

    if not deadlines:
        return None

    return max(deadlines)


def _sync_order_status_for_time(order: Order, order_items, checkins, now):
    if order.status in [Order.OrderStatus.cancelled, Order.OrderStatus.completed]:
        return order.status

    validated_exists = any(
        checkin.status == TicketCheckIn.STATUS_VALIDATED for checkin in checkins
    )

    if validated_exists:
        deadline = _get_order_completion_deadline(order, order_items, checkins, now)
        if deadline and now > deadline:
            order.status = Order.OrderStatus.completed
            order.save(update_fields=["status", "updated_at"])
            return order.status

    return order.status


class OrderView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, transaction_id):
        try:
            return Order.objects.get(transaction_id=transaction_id)
        except Order.DoesNotExist:
            raise Http404

    def _has_order_access(self, user, order):
        """Solo el pasajero (comprador) o staff pueden acceder al viaje"""
        if user.is_staff or user.is_superuser:
            return True
        return order.user_id == user.id

    def _can_edit_order(self, user):
        """Solo el staff puede editar viajes"""
        return user.is_staff or user.is_superuser
        
    def get(self, request,*args, **kwargs):
        if "pk" in kwargs:
            order = self.get_object(kwargs["pk"])
            if not self._has_order_access(request.user, order):
                return Response(
                    {'error': 'No tienes permiso para ver este viaje'},
                    status=status.HTTP_403_FORBIDDEN,
                )
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        else:
            user = request.user
            if user.is_staff or user.is_superuser:
                orders = Order.objects.all()
            else:
                # Obtener órdenes como comprador y como vendedor (si tiene productos)
                from django.db.models import Q
                orders = (
                    Order.objects
                    .filter(
                        Q(user=user) | Q(orderitem__product__vendor=user)
                    )
                    .distinct()
                )
            paginator = MediumSetPagination()
            result_page = paginator.paginate_queryset(orders, request)
            serializer = OrderSerializer(result_page, many=True)
            return paginator.get_paginated_response(serializer.data)
    
    def put(self, request, *args, **kwargs):
        order = self.get_object(kwargs["pk"])
        if not self._can_edit_order(request.user):
            return Response(
                {'error': 'Solo el equipo interno puede actualizar pedidos'},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = OrderSerializer(order, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    
class ListOrdersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        user = self.request.user
        try:
            orders = Order.objects.order_by('-date_issued').filter(user=user)
            result = []

            for order in orders:
                order_items = list(
                    OrderItem.objects.filter(order=order).select_related("product")
                )
                checkins = list(
                    TicketCheckIn.objects.filter(order_item__order=order).select_related(
                        "order_item",
                        "order_item__product",
                        "order_item__order",
                    )
                )
                now = timezone.now()
                expired_count = 0
                total_checkins = len(checkins)
                validated_exists = False
                for checkin in checkins:
                    if checkin.status == TicketCheckIn.STATUS_VALIDATED:
                        validated_exists = True
                        continue
                    if checkin.status == TicketCheckIn.STATUS_PENDING and _is_ticket_expired(checkin, now):
                        checkin.status = TicketCheckIn.STATUS_EXPIRED
                        checkin.updated_at = now
                        checkin.save(update_fields=["status", "updated_at"])
                    if checkin.status == TicketCheckIn.STATUS_EXPIRED:
                        expired_count += 1

                derived_status = _sync_order_status_for_time(order, order_items, checkins, now)
                if (
                    derived_status not in [Order.OrderStatus.completed, Order.OrderStatus.cancelled]
                    and total_checkins
                    and not validated_exists
                    and expired_count == total_checkins
                ):
                    derived_status = TicketCheckIn.STATUS_EXPIRED

                item = {}
                item['status'] = derived_status
                item['transaction_id'] = order.transaction_id
                item['amount'] = order.amount
                item['shipping_price'] = order.shipping_price
                item['date_issued'] = order.date_issued
                item['address_line_1'] = order.address_line_1
                item['address_line_2'] = order.address_line_2
                item['city'] = order.city
                item['state_province_region'] = order.state_province_region

                result.append(item)
            
            return Response(
                {'orders': result},
                status=status.HTTP_200_OK
            )
        except:
            return Response(
                {'error': 'Error al obtener los viajes'},
                status=status.HTTP_404_NOT_FOUND
            )


class ListOrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, transactionId, format=None):
        user = self.request.user
        try:
            order = Order.objects.get(transaction_id=transactionId)
        except Order.DoesNotExist:
            return Response(
                {'error': 'El viaje con este ID no existe'},
                status=status.HTTP_404_NOT_FOUND
            )

        is_staff = user.is_staff or user.is_superuser
        is_buyer = order.user_id == user.id

        if not (is_staff or is_buyer):
            return Response(
                {'error': 'No tienes permiso para consultar este viaje'},
                status=status.HTTP_403_FORBIDDEN
            )

        order_items = list(
            OrderItem.objects.select_related('product')
            .order_by('-date_added')
            .filter(order=order)
        )

        checkins = list(
            TicketCheckIn.objects.filter(order_item__order=order).select_related(
                "order_item",
                "order_item__product",
                "order_item__order",
            )
        )
        now = timezone.now()
        expired_count = 0
        total_checkins = len(checkins)
        validated_exists = False
        for checkin in checkins:
            if checkin.status == TicketCheckIn.STATUS_VALIDATED:
                validated_exists = True
                continue
            if checkin.status == TicketCheckIn.STATUS_PENDING and _is_ticket_expired(checkin, now):
                checkin.status = TicketCheckIn.STATUS_EXPIRED
                checkin.updated_at = now
                checkin.save(update_fields=["status", "updated_at"])
            if checkin.status == TicketCheckIn.STATUS_EXPIRED:
                expired_count += 1

        derived_status = _sync_order_status_for_time(order, order_items, checkins, now)
        if (
            derived_status not in [Order.OrderStatus.completed, Order.OrderStatus.cancelled]
            and total_checkins
            and not validated_exists
            and expired_count == total_checkins
        ):
            derived_status = TicketCheckIn.STATUS_EXPIRED

        result = {
            'status': derived_status,
            'transaction_id': order.transaction_id,
            'amount': order.amount,
            'full_name': order.full_name,
            'address_line_1': order.address_line_1,
            'address_line_2': order.address_line_2,
            'city': order.city,
            'state_province_region': order.state_province_region,
            'postal_zip_code': order.postal_zip_code,
            'country_region': order.country_region,
            'telephone_number': order.telephone_number,
            'shipping_name': order.shipping_name,
            'shipping_time': order.shipping_time,
            'shipping_price': order.shipping_price,
            'date_issued': order.date_issued,
            'order_items': [],
        }

        for order_item in order_items:
                    result['order_items'].append(
                        {
                            'name': order_item.name,
                            'price': order_item.price,
                            'count': order_item.count,
                            'product_id': str(order_item.product.id),
                            'order_item_id': order_item.id,
                            'has_review': hasattr(order_item, 'review'),
                        }
                    )

        return Response({'order': result}, status=status.HTTP_200_OK)


class TicketCheckInView(APIView):
    permission_classes = [IsAuthenticated]

    def get_order(self, transaction_id: str) -> Order:
        try:
            return Order.objects.get(transaction_id=transaction_id)
        except Order.DoesNotExist:
            raise Http404

    def get(self, request, transaction_id):
        order = self.get_order(transaction_id)
        allowed = (
            request.user.is_staff
            or request.user.is_superuser
            or order.user_id == request.user.id
            or _can_issue_tickets(request.user, order)
        )
        if not allowed:
            return Response(
                {"detail": "No tienes permisos para ver estos pases."},
                status=status.HTTP_403_FORBIDDEN,
            )
        checkins = TicketCheckIn.objects.filter(order_item__order=order).select_related(
            "order_item",
            "order_item__product",
            "order_item__order",
            "validated_by",
            "generated_by",
        )
        now = timezone.now()
        for checkin in checkins:
            if (
                checkin.status == TicketCheckIn.STATUS_PENDING
                and _is_ticket_expired(checkin, now)
            ):
                checkin.status = TicketCheckIn.STATUS_EXPIRED
                checkin.updated_at = now
                checkin.save(update_fields=["status", "updated_at"])
        serializer = TicketCheckInSerializer(checkins, many=True)
        return Response(serializer.data)

    def post(self, request, transaction_id):
        order = self.get_order(transaction_id)
        if not _can_issue_tickets(request.user, order):
            return Response(
                {"detail": "Solo validadores, staff o el vendedor pueden emitir pases."},
                status=status.HTTP_403_FORBIDDEN,
            )

        existing_checkins = TicketCheckIn.objects.filter(order_item__order=order)
        if existing_checkins.exists():
            serializer = TicketCheckInSerializer(existing_checkins, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        seat_payload = {}
        for entry in request.data.get("items", []):
            try:
                key = str(entry.get("order_item"))
            except Exception:
                continue
            seat_numbers = entry.get("seat_numbers") or []
            formatted = [
                str(value).strip()
                for value in seat_numbers
                if str(value or "").strip()
            ]
            seat_payload[key] = formatted

        created = []
        for item in OrderItem.objects.filter(order=order):
            seat_numbers = seat_payload.get(str(item.id), [])
            checkin = TicketCheckIn(
                order_item=item,
                seat_numbers=seat_numbers,
                seat_count=len(seat_numbers) or max(item.count, 1),
                generated_by=request.user,
            )
            checkin.save()
            created.append(checkin)

        serializer = TicketCheckInSerializer(created, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TicketCheckInValidateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = (request.data.get("code") or "").strip()
        if not code:
            return Response(
                {"detail": "Debes enviar un código de pase."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            checkin = TicketCheckIn.objects.select_related(
                "order_item",
                "order_item__order",
                "order_item__product",
                "order_item__product__vendor",
            ).get(code=code)
        except TicketCheckIn.DoesNotExist:
            return Response(
                {"detail": "El código enviado no existe."},
                status=status.HTTP_404_NOT_FOUND,
            )

        order = checkin.order_item.order
        if not _can_validate_ticket(request.user, order):
            return Response(
                {"detail": "No tienes permisos para validar este pase."},
                status=status.HTTP_403_FORBIDDEN,
            )
        now = timezone.now()
        if checkin.status == TicketCheckIn.STATUS_EXPIRED or _is_ticket_expired(checkin, now):
            if checkin.status != TicketCheckIn.STATUS_EXPIRED:
                checkin.status = TicketCheckIn.STATUS_EXPIRED
                checkin.updated_at = now
                checkin.save(update_fields=["status", "updated_at"])
            return Response(
                {"detail": "El pase expiro y no puede ser redimido."},
                status=status.HTTP_410_GONE,
            )

        if checkin.status == TicketCheckIn.STATUS_VALIDATED:
            serializer = TicketCheckInSerializer(checkin)
            return Response(
                {
                    "detail": "Este pase ya fue validado.",
                    "ticket": serializer.data,
                },
                status=status.HTTP_409_CONFLICT,
            )

        checkin.status = TicketCheckIn.STATUS_VALIDATED
        checkin.validated_by = request.user
        checkin.validated_at = timezone.now()
        checkin.save(update_fields=["status", "validated_by", "validated_at", "updated_at"])

        if order.status == Order.OrderStatus.pending:
            order.status = Order.OrderStatus.in_progress
            order.save(update_fields=["status"])

        serializer = TicketCheckInSerializer(checkin)
        return Response(serializer.data, status=status.HTTP_200_OK)
