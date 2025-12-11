# products/views.py

from decimal import Decimal, InvalidOperation

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Product, RouteStop
from .serializers import (
    ProductSerializer,
    ProductMinimalSerializer,
    RouteStopSerializer,
)
from ..utils.pagination import LargeSetPagination
from django.http import Http404
from django.db.models import OuterRef, Subquery, Sum, IntegerField
from django.db.models.functions import Coalesce
from django.utils import timezone
from apps.cart.models import CartItem
from apps.cart.seat_manager import (
    normalize_departure,
    seat_capacity as resolve_seat_capacity,
    taken_seats,
    ACTIVE_ORDER_STATUSES,
)
from apps.orders.models import OrderItem


def annotate_reservations(queryset):
    now = timezone.now()
    active_reservations = (
        CartItem.objects.filter(
            product=OuterRef("pk"),
            reserved_until__isnull=False,
            reserved_until__gt=now,
        )
        .order_by("-reserved_until")
    )
    reserved_seats = (
        CartItem.objects.filter(
            product=OuterRef("pk"),
            reserved_until__isnull=False,
            reserved_until__gt=now,
        )
        .values("product")
        .annotate(total=Sum("count"))
        .values("total")[:1]
    )
    return queryset.annotate(
        reservation_expires_at=Subquery(
            active_reservations.values("reserved_until")[:1]
        ),
        reservation_user_id=Subquery(
            active_reservations.values("cart__user_id")[:1]
        ),
        active_reserved_seats=Coalesce(
            Subquery(reserved_seats, output_field=IntegerField()), 0
        ),
    )


def _get_user_city(user):
    profile = getattr(user, "social_profile", None)
    if not profile:
        return None
    return getattr(profile, "city", None)


def _user_is_validator(user):
    return getattr(user, "rol", None) == "validator"


def _user_is_driver(user):
    return getattr(user, "rol", None) == "driver"


def can_manage_route(user, product=None):
    if not user or not user.is_authenticated:
        return False
    if user.is_staff or getattr(user, "is_superuser", False):
        return True
    if _user_is_validator(user):
        if not product:
            return True
        validator_city = _get_user_city(user)
        if validator_city:
            return product.city == validator_city
        return True
    if product is None:
        return False
    return product.vendor_id == user.id


def can_create_route(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_staff or getattr(user, "is_superuser", False):
        return True
    return _user_is_validator(user)


def can_update_live_location(user, product):
    if not user or not user.is_authenticated:
        return False
    if user.is_staff or getattr(user, "is_superuser", False):
        return True
    if _user_is_validator(user):
        validator_city = _get_user_city(user)
        if validator_city:
            return product.city == validator_city
        return True
    if _user_is_driver(user):
        driver_city = _get_user_city(user)
        if driver_city:
            return product.city == driver_city
        return False
    return product.vendor_id == user.id
class ProductAPIView(APIView):
    """
    GET  /api/products/           -> list own products + total
    GET  /api/products/{pk}/      -> detail (only if owner or admin)
    POST /api/products/           -> create (only vendor)
    PUT  /api/products/{pk}/      -> update (only owner or admin)
    """
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        base_qs = (
            Product.objects.all()
            .select_related('vendor', 'vendor__social_profile')
            .prefetch_related('images', 'stops', 'operating_slots')
        )
        return annotate_reservations(base_qs)

    def get(self, request, *args, **kwargs):
        user = request.user

        # Detail view
        if 'pk' in kwargs:
            try:
                product = self.get_queryset().get(pk=kwargs['pk'])
            except Product.DoesNotExist:
                return Response(
                    {'detail': 'Product not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )
            # Users only see their own products
            if not can_manage_route(user, product):
                return Response(
                    {'detail': 'Not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )
            serializer = ProductSerializer(product, context={'request': request})
            return Response(serializer.data)

        # List view - filter to user's own products or ciudad
        qs = self.get_queryset()
        if user.is_staff:
            pass
        elif _user_is_validator(user):
            validator_city = _get_user_city(user)
            if validator_city:
                qs = qs.filter(city=validator_city)
        else:
            qs = qs.filter(vendor=user)

        city_filter = request.query_params.get("city")
        if city_filter:
            qs = qs.filter(city__iexact=city_filter)

        paginator = LargeSetPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = ProductSerializer(page, many=True, context={'request': request})
        return paginator.get_paginated_response(serializer.data)
      
      
    def post(self, request, *args, **kwargs):
        user = request.user
        if not can_create_route(user):
            return Response(
                {'detail': 'Solo los validadores o administradores pueden crear rutas.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ProductSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            prod = serializer.save(vendor=user)
            
            return Response(
                ProductSerializer(prod, context={'request': request}).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, *args, **kwargs):
        user = request.user
        try:
            product = Product.objects.get(pk=kwargs['pk'])
        except Product.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if not can_manage_route(user, product):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        
        serializer = ProductSerializer(
            product, data=request.data, partial=False, context={'request': request}
        )
        if serializer.is_valid():
            prod = serializer.save(vendor=user)
            return Response(ProductSerializer(prod, context={'request': request}).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, *args, **kwargs):
        user = request.user
        try:
            product = Product.objects.get(pk=kwargs['pk'])
        except Product.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if not can_manage_route(user, product):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ProductSerializer(
            product, data=request.data, partial=True, context={'request': request}
        )
        if serializer.is_valid():
            prod = serializer.save()
            return Response(ProductSerializer(prod, context={'request': request}).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductListAPIView(APIView):
  """
  Lista productos públicos, permite búsqueda por nombre y filtrado por categoría.
  """
  permission_classes = [AllowAny]
  def get_objects(self):
    base_qs = (
      Product.objects.filter(is_available=True)
      .select_related('vendor', 'vendor__social_profile')
      .prefetch_related('images', 'stops', 'operating_slots')
    )
    return annotate_reservations(base_qs)
    
  def get(self, request, *args, **kwargs):
    identificador = request.query_params.get('id')
    if identificador:
      product = self.get_objects().filter(pk=identificador).first()
      if not product:
        return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
      serializer = ProductSerializer(product, context={'request': request})
      return Response(serializer.data)
    
    else:
      search = request.query_params.get('search', '')
      vendor_id = request.query_params.get('vendor')
      city = request.query_params.get('city', '')
      qs = self.get_objects()
      if search:
        qs = qs.filter(name__icontains=search)
      if vendor_id:
        qs = qs.filter(vendor__id=vendor_id)
      if city:
        qs = qs.filter(city=city)
      paginator = LargeSetPagination()
      page = paginator.paginate_queryset(qs, request, view=self)
      serializer = ProductMinimalSerializer(page, many=True, context={'request': request})
      return paginator.get_paginated_response(serializer.data)


class RouteSeatMapAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, product_id):
        product = get_object_or_404(Product, pk=product_id)
        try:
            departure_date, departure_time = normalize_departure(
                request.query_params.get("date"),
                request.query_params.get("time"),
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        capacity = resolve_seat_capacity(product)
        blocked = taken_seats(
            product=product,
            departure_date=departure_date,
            departure_time=departure_time,
        )

        my_seats = set()
        user = request.user if request.user.is_authenticated else None

        if user:
            my_cart_items = CartItem.objects.filter(
                cart__user=user,
                product=product,
                departure_date=departure_date,
                departure_time=departure_time,
                reserved_until__gt=timezone.now(),
            )
            for entry in my_cart_items:
                my_seats.update(str(seat) for seat in entry.seat_numbers or [])

            my_orders = OrderItem.objects.filter(
                order__user=user,
                product=product,
                departure_date=departure_date,
                departure_time=departure_time,
                order__status__in=ACTIVE_ORDER_STATUSES,
            )
            for entry in my_orders:
                my_seats.update(str(seat) for seat in entry.seat_numbers or [])

        seat_map = []
        available = 0
        for seat_number in range(1, capacity + 1):
            label = str(seat_number)
            if label in my_seats:
                status_label = "mine"
            elif label in blocked:
                status_label = "reserved"
            else:
                status_label = "available"
                available += 1
            seat_map.append({"number": label, "status": status_label})

        return Response(
            {
                "date": departure_date.isoformat(),
                "time": departure_time,
                "total_seats": capacity,
                "available_seats": available,
                "seat_map": seat_map,
                "my_seats": sorted(my_seats),
            },
            status=status.HTTP_200_OK,
        )


class RouteStopAPIView(APIView):
    """
    Gestiona las paradas de una ruta.
    GET    /api/products/<product_id>/stops/           -> lista paradas de la ruta
    POST   /api/products/<product_id>/stops/           -> crear parada
    PUT    /api/products/<product_id>/stops/<stop_id>/ -> actualizar parada
    DELETE /api/products/<product_id>/stops/<stop_id>/ -> eliminar parada
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, product_id, stop_id=None):
        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Detail view
        if stop_id:
            try:
                stop = RouteStop.objects.get(pk=stop_id, product=product)
            except RouteStop.DoesNotExist:
                return Response({'detail': 'Stop not found.'}, status=status.HTTP_404_NOT_FOUND)
            serializer = RouteStopSerializer(stop)
            return Response(serializer.data)

        # List view
        stops = RouteStop.objects.filter(product=product).order_by('stop_order')
        serializer = RouteStopSerializer(stops, many=True)
        return Response(serializer.data)

    def post(self, request, product_id):
        user = request.user
        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Only owner or admin can add stops
        if not can_manage_route(user, product):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = RouteStopSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(product=product)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, product_id, stop_id):
        user = request.user
        try:
            product = Product.objects.get(pk=product_id)
            stop = RouteStop.objects.get(pk=stop_id, product=product)
        except (Product.DoesNotExist, RouteStop.DoesNotExist):
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if not can_manage_route(user, product):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = RouteStopSerializer(stop, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, product_id, stop_id):
        user = request.user
        try:
            product = Product.objects.get(pk=product_id)
            stop = RouteStop.objects.get(pk=stop_id, product=product)
        except (Product.DoesNotExist, RouteStop.DoesNotExist):
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if not can_manage_route(user, product):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = RouteStopSerializer(stop, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, product_id, stop_id):
        user = request.user
        try:
            product = Product.objects.get(pk=product_id)
            stop = RouteStop.objects.get(pk=stop_id, product=product)
        except (Product.DoesNotExist, RouteStop.DoesNotExist):
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if not can_manage_route(user, product):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        stop.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RouteLiveLocationAPIView(APIView):
    """
    Permite consultar y actualizar la ubicación en vivo de un bus.
    """

    permission_classes = [IsAuthenticated]

    def _get_product(self, product_id):
        try:
            return Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            raise Http404

    def _serialize_live_location(self, product):
        if product.live_latitude is None or product.live_longitude is None:
            return None
        payload = {
            "latitude": float(product.live_latitude),
            "longitude": float(product.live_longitude),
        }
        if product.live_status_updated_at:
            payload["updated_at"] = product.live_status_updated_at.isoformat()
        if product.live_status_note:
            payload["note"] = product.live_status_note
        return payload

    def get(self, request, product_id):
        product = self._get_product(product_id)
        return Response(
            {
                "live_location": self._serialize_live_location(product),
                "live_status_updated_at": product.live_status_updated_at.isoformat()
                if product.live_status_updated_at
                else None,
            }
        )

    def patch(self, request, product_id):
        product = self._get_product(product_id)
        if not can_update_live_location(request.user, product):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        if str(request.data.get("clear", "")).lower() in {"1", "true"}:
            product.live_latitude = None
            product.live_longitude = None
            product.live_status_note = ""
            product.live_status_updated_at = timezone.now()
            product.save(
                update_fields=[
                    "live_latitude",
                    "live_longitude",
                    "live_status_note",
                    "live_status_updated_at",
                ]
            )
            return Response(
                {
                    "live_location": None,
                    "live_status_updated_at": product.live_status_updated_at.isoformat(),
                }
            )

        latitude = request.data.get("latitude")
        longitude = request.data.get("longitude")
        if latitude in (None, "") or longitude in (None, ""):
            return Response(
                {'detail': 'Debes enviar latitude y longitude.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            lat_value = Decimal(str(latitude))
            lng_value = Decimal(str(longitude))
        except (InvalidOperation, TypeError, ValueError):
            return Response(
                {'detail': 'Formato de coordenadas inválido.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        note = request.data.get("note", "")
        if note and len(note) > 200:
            note = note[:200]

        product.live_latitude = lat_value
        product.live_longitude = lng_value
        product.live_status_note = note
        product.live_status_updated_at = timezone.now()
        product.save(
            update_fields=[
                "live_latitude",
                "live_longitude",
                "live_status_note",
                "live_status_updated_at",
            ]
        )

        return Response(
            {
                "live_location": self._serialize_live_location(product),
                "live_status_updated_at": product.live_status_updated_at.isoformat(),
            }
        )
