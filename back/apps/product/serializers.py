# products/serializers.py

from rest_framework import serializers
from .models import Product, ProductImage, RouteStop, RouteOperatingSlot
from apps.user.models import UserAccount, UserProfile
from apps.cart.utils import seconds_until
from apps.cart.seat_manager import seat_capacity as resolve_seat_capacity
from django.utils import timezone
from apps.cart.models import CartItem


def build_reservation_payload(obj, request):
    default_payload = {
        "is_reserved": False,
        "reserved_by_me": False,
        "reserved_until": None,
        "seconds_left": None,
    }
    expires_at = getattr(obj, "reservation_expires_at", None)
    reserved_user_id = getattr(obj, "reservation_user_id", None)
    if not expires_at:
        active_item = (
            CartItem.objects.select_related("cart__user")
            .filter(product=obj, reserved_until__gt=timezone.now())
            .order_by("-reserved_until")
            .first()
        )
        if not active_item:
            return default_payload
        expires_at = active_item.reserved_until
        reserved_user_id = active_item.cart.user_id
    seconds_left = seconds_until(expires_at)
    user = getattr(request, "user", None)
    is_authenticated = bool(user and getattr(user, "is_authenticated", False))
    reserved_by_me = (
        bool(
            is_authenticated
            and reserved_user_id
            and str(user.id) == str(reserved_user_id)
        )
    )
    return {
        "is_reserved": True,
        "reserved_by_me": reserved_by_me,
        "reserved_until": expires_at.isoformat(),
        "seconds_left": seconds_left,
    }


class VendorSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    city = serializers.SerializerMethodField()
    department = serializers.SerializerMethodField()
    address_line = serializers.SerializerMethodField()
    location_label = serializers.SerializerMethodField()
    latitude = serializers.SerializerMethodField()
    longitude = serializers.SerializerMethodField()

    class Meta:
        model  = UserAccount
        fields = [
            'id',
            'full_name',
            'email',
            'city',
            'department',
            'address_line',
            'location_label',
            'latitude',
            'longitude',
        ]

    def _get_profile(self, obj):
        try:
            return obj.social_profile
        except (UserProfile.DoesNotExist, AttributeError):
            return None

    def get_city(self, obj):
        profile = self._get_profile(obj)
        return getattr(profile, "city", "") if profile else ""

    def get_department(self, obj):
        profile = self._get_profile(obj)
        return getattr(profile, "department", "") if profile else ""

    def get_address_line(self, obj):
        profile = self._get_profile(obj)
        return getattr(profile, "address_line", "") if profile else ""

    def get_location_label(self, obj):
        profile = self._get_profile(obj)
        return getattr(profile, "location", "") if profile else ""

    def get_latitude(self, obj):
        profile = self._get_profile(obj)
        return getattr(profile, "latitude", None) if profile else None

    def get_longitude(self, obj):
        profile = self._get_profile(obj)
        return getattr(profile, "longitude", None) if profile else None

class RouteStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteStop
        fields = ['id', 'name', 'latitude', 'longitude', 'stop_order', 'eta_minutes']


class RouteOperatingSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteOperatingSlot
        fields = [
            "id",
            "day_of_week",
            "specific_date",
            "start_time",
            "end_time",
            "is_holiday",
            "is_enabled",
            "notes",
        ]
        read_only_fields = ["id"]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'display_order', 'is_primary', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']


class ProductSerializer(serializers.ModelSerializer):
    # write-only uploads
    image = serializers.ImageField(write_only=True, required=False)
    # relaciones
    images          = ProductImageSerializer(many=True, read_only=True)
    stops           = RouteStopSerializer(many=True, required=False)
    operating_slots = RouteOperatingSlotSerializer(many=True, required=False)
    vendor_detail   = VendorSerializer(source='vendor', read_only=True)
    reservation = serializers.SerializerMethodField()
    live_location = serializers.SerializerMethodField()

    # dejamos vendor PK read_only (se asigna en la vista)
    vendor = serializers.PrimaryKeyRelatedField(read_only=True, source='vendor.id')

    availability = serializers.SerializerMethodField()

    available_seats = serializers.SerializerMethodField()
    seat_capacity = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 
            'vendor', 'vendor_detail',
            'name', 'slug', 'description',
            'price', 'discount_percent', 'currency',
            'stock', 'is_available',
            'city', 'route_color', 'boarding_point', 'dropoff_point',
            'duration_minutes', 'departure_times', 'departure_schedule', 'route_path',
            'timezone', 'operating_days', 'operating_hours', 'holiday_hours',
            'operating_slots',
            'stops',
            'created_at', 'updated_at',
            'images', 'image',
            'availability', 'reservation', 'available_seats', 'seat_capacity',
            'live_status_note', 'live_status_updated_at', 'live_location',
        ]
        read_only_fields = [
            'id',
            'slug',
            'created_at',
            'updated_at',
            'vendor',
            'live_status_updated_at',
        ]

    def get_availability(self, obj):
        return obj.is_available and obj.stock > 0

    def get_reservation(self, obj):
        request = self.context.get("request")
        return build_reservation_payload(obj, request)

    def get_available_seats(self, obj):
        return resolve_seat_capacity(obj)

    def get_seat_capacity(self, obj):
        return resolve_seat_capacity(obj)

    def get_live_location(self, obj):
        if obj.live_latitude is None or obj.live_longitude is None:
            return None
        payload = {
            "latitude": float(obj.live_latitude),
            "longitude": float(obj.live_longitude),
        }
        if obj.live_status_updated_at:
            payload["updated_at"] = obj.live_status_updated_at.isoformat()
        if obj.live_status_note:
            payload["note"] = obj.live_status_note
        return payload

    def create(self, validated_data):
        image_file = validated_data.pop('image', None)
        operating_slots_data = validated_data.pop('operating_slots', [])
        stops_data = validated_data.pop('stops', [])
        product    = super().create(validated_data)
        if stops_data:
            self._sync_stops(product, stops_data)
        if operating_slots_data:
            self._sync_operating_slots(product, operating_slots_data)
        
        # Procesar múltiples medios si existen
        request = self.context.get('request')
        if request and request.data.get('media_count'):
            self._process_media(product, request)
        elif image_file:
            # Retrocompatibilidad: imagen única
            ProductImage.objects.create(
                product=product, image=image_file, display_order=0, is_primary=True
            )
        return product

    def update(self, instance, validated_data):
        image_file = validated_data.pop('image', None)
        operating_slots_data = validated_data.pop('operating_slots', None)
        stops_data = validated_data.pop('stops', None)
        product    = super().update(instance, validated_data)
        if stops_data is not None:
            self._sync_stops(product, stops_data)
        if operating_slots_data is not None:
            self._sync_operating_slots(product, operating_slots_data)
        
        # Procesar múltiples imágenes si existen
        request = self.context.get('request')
        if request and request.data.get('media_count'):
            media_count = int(request.data.get('media_count', 0))
            
            # Determinar si se debe limpiar las imágenes existentes
            # Si replace_all=true, eliminar todas las imágenes existentes
            replace_all = request.data.get('replace_all', 'false').lower() == 'true'
            
            if replace_all and media_count > 0:
                # Reemplazar todas las imágenes
                product.images.all().delete()
                self._process_media(product, request)
            elif media_count > 0:
                # Anexar nuevas imágenes (mantener las existentes)
                # No eliminar imágenes existentes, solo agregar nuevas
                self._process_media(product, request, append_mode=True)
        elif image_file:
            # Retrocompatibilidad: agregar nueva imagen sin borrar las anteriores
            ProductImage.objects.create(
                product=product, image=image_file, display_order=0
            )
        return product

    def _sync_operating_slots(self, product, slots_payload):
        product.operating_slots.all().delete()
        to_create = []
        for slot_data in slots_payload:
            if not slot_data:
                continue
            data = slot_data.copy()
            data.pop("id", None)
            to_create.append(RouteOperatingSlot(product=product, **data))
        if to_create:
            RouteOperatingSlot.objects.bulk_create(to_create)
    
    def _sync_stops(self, product, stops_payload):
        product.stops.all().delete()
        to_create = []
        for index, stop_data in enumerate(stops_payload):
            if not stop_data:
                continue
            to_create.append(
                RouteStop(
                    product=product,
                    name=stop_data.get("name") or f"Parada {index + 1}",
                    latitude=stop_data["latitude"],
                    longitude=stop_data["longitude"],
                    stop_order=stop_data.get("stop_order", index),
                    eta_minutes=stop_data.get("eta_minutes"),
                )
            )
        if to_create:
            RouteStop.objects.bulk_create(to_create)
    
    def _process_media(self, product, request, append_mode=False):
        """Procesa múltiples imágenes del request
        
        Args:
            product: Instancia del producto
            request: Request HTTP
            append_mode: Si es True, anexa imágenes sin eliminar las existentes
        """
        media_count = int(request.data.get('media_count', 0))
        
        # Si estamos en modo anexar, obtener el último display_order
        base_order = 0
        if append_mode:
            last_image = product.images.order_by('-display_order').first()
            base_order = (last_image.display_order + 1) if last_image else 0
        
        for i in range(media_count):
            media_file = request.FILES.get(f'media_{i}')
            display_order = int(request.data.get(f'media_{i}_order', i)) + base_order
            is_primary = request.data.get(f'media_{i}_primary', 'false').lower() == 'true'
            
            if not media_file:
                continue
            
            # Si está marcada como principal, desmarcar otras
            if is_primary:
                ProductImage.objects.filter(product=product).update(is_primary=False)
            
            ProductImage.objects.create(
                product=product,
                image=media_file,
                display_order=display_order,
                is_primary=is_primary
            )
class ProductMinimalSerializer(serializers.ModelSerializer):
  first_image = serializers.SerializerMethodField()
  availability = serializers.SerializerMethodField()
  vendor_detail = VendorSerializer(source='vendor', read_only=True)
  reservation = serializers.SerializerMethodField()
  stops = RouteStopSerializer(many=True, read_only=True)
  operating_slots = RouteOperatingSlotSerializer(many=True, read_only=True)
  available_seats = serializers.SerializerMethodField()
  live_location = serializers.SerializerMethodField()
  seat_capacity = serializers.SerializerMethodField()

  class Meta:
    model = Product
    fields = [
      'id', 'name', 'price', 'discount_percent', 'stock', 'is_available',
      'first_image', 'availability',
      'vendor_detail', 'reservation',
      'city', 'route_color', 'boarding_point', 'dropoff_point',
      'duration_minutes', 'departure_times', 'departure_schedule', 'route_path',
      'timezone', 'operating_days', 'operating_hours', 'holiday_hours',
      'operating_slots', 'live_status_note', 'live_status_updated_at',
      'stops', 'live_location',
      'available_seats', 'seat_capacity',
    ]

  def get_first_image(self, obj):
    # Buscar imagen principal
    primary_image = obj.images.filter(is_primary=True).first()
    if primary_image:
      request = self.context.get('request')
      if request:
        return request.build_absolute_uri(primary_image.image.url)
      return primary_image.image.url
    
    # Fallback: primera imagen disponible
    image = obj.images.first()
    if image:
      request = self.context.get('request')
      if request:
        return request.build_absolute_uri(image.image.url)
      return image.image.url
    
    return None

  def get_availability(self, obj):
    return obj.is_available and obj.stock > 0

  def get_reservation(self, obj):
    request = self.context.get("request")
    return build_reservation_payload(obj, request)

  def get_available_seats(self, obj):
    return resolve_seat_capacity(obj)

  def get_live_location(self, obj):
    if obj.live_latitude is None or obj.live_longitude is None:
      return None
    payload = {
      "latitude": float(obj.live_latitude),
      "longitude": float(obj.live_longitude),
    }
    if obj.live_status_updated_at:
      payload["updated_at"] = obj.live_status_updated_at.isoformat()
    if obj.live_status_note:
      payload["note"] = obj.live_status_note
    return payload

  def get_seat_capacity(self, obj):
    return resolve_seat_capacity(obj)
