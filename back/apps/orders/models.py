from django.db import models
from apps.product.models import Product
from .countries import Countries
from datetime import datetime
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid
import secrets

User = get_user_model()

class Order(models.Model):
    class OrderStatus(models.TextChoices):
        pending = 'pending'  # Viaje reservado, pendiente de inicio
        in_progress = 'in_progress'  # Viaje en curso
        completed = 'completed'  # Viaje completado
        cancelled = 'cancelled'  # Viaje cancelado
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    status = models.CharField(
        max_length=50, choices=OrderStatus.choices, default=OrderStatus.pending)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    transaction_id = models.CharField(max_length=255, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)  # Cambiado max_digits
    full_name = models.CharField(max_length=255)
    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=255)
    state_province_region = models.CharField(max_length=255)
    postal_zip_code = models.CharField(max_length=20)
    country_region = models.CharField(
        max_length=255, choices=Countries.choices, default=Countries.Colombia)
    telephone_number = models.CharField(max_length=255)
    shipping_name = models.CharField(max_length=255, blank=True, default='')  # Zona/Ruta del viaje
    shipping_time = models.CharField(max_length=255, blank=True, default='')  # Hora estimada
    shipping_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Precio del viaje
    date_issued = models.DateTimeField(default=datetime.now)  # Fecha de reserva
    trip_start_time = models.DateTimeField(null=True, blank=True)  # Hora de inicio del viaje
    trip_end_time = models.DateTimeField(null=True, blank=True)  # Hora de fin del viaje
    notification_sent = models.BooleanField(default=False)  # Notificación 15min enviada
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Viaje'
        verbose_name_plural = 'Viajes'
        ordering = ['-created_at']
        
    def __str__(self):
        return self.transaction_id


class OrderItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.DO_NOTHING)
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=15, decimal_places=2)
    count = models.IntegerField()
    departure_date = models.DateField(null=True, blank=True)
    departure_time = models.CharField(max_length=10, blank=True)
    seat_numbers = models.JSONField(default=list, blank=True)
    seat_passengers = models.JSONField(default=dict, blank=True)
    date_added = models.DateTimeField(default=datetime.now)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Producto de Orden'
        verbose_name_plural = 'Productos de Orden'
        ordering = ['-created_at']
        
    def __str__(self):
        return self.name


class TicketCheckIn(models.Model):
    STATUS_PENDING = "pending"
    STATUS_VALIDATED = "validated"
    STATUS_CANCELLED = "cancelled"
    STATUS_EXPIRED = "expired"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pendiente"),
        (STATUS_VALIDATED, "Validado"),
        (STATUS_CANCELLED, "Cancelado"),
        (STATUS_EXPIRED, "Expirado"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_item = models.ForeignKey(
        OrderItem, on_delete=models.CASCADE, related_name="checkins"
    )
    code = models.CharField(max_length=20, unique=True, editable=False)
    seat_count = models.PositiveIntegerField(default=1)
    seat_numbers = models.JSONField(default=list, blank=True)
    seat_passengers = models.JSONField(default=dict, blank=True)
    deeplink = models.CharField(max_length=255, editable=False)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING
    )
    generated_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="generated_checkins",
    )
    validated_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="validated_checkins",
    )
    validated_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Pase QR"
        verbose_name_plural = "Pases QR"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.code} – {self.order_item.name}"

    @staticmethod
    def _generate_code():
        token = secrets.token_urlsafe(5).upper()
        return token.replace("-", "")[:12]

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = self._generate_code()
        if not isinstance(self.seat_numbers, list):
            self.seat_numbers = []
        self.deeplink = f"paceito://checkin/{self.code}"
        return super().save(*args, **kwargs)
