import logging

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
                item = {}
                item['status'] = order.status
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

        order_items = (
            OrderItem.objects.select_related('product')
            .order_by('-date_added')
            .filter(order=order)
        )

        result = {
            'status': order.status,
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
            "order_item", "order_item__product"
        )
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
