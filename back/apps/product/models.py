# products/models.py

import uuid
import os
from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.core.exceptions import ValidationError



def product_image_path(instance, filename):
    """
    Retorna la ruta: users/{vendor_id}/products/{product_id}/images/{filename}
    """
    ext = os.path.splitext(filename)[1]
    timestamp = uuid.uuid4().hex[:8]
    new_filename = f"img_{timestamp}{ext}"
    return f"users/{instance.product.vendor.id}/products/{instance.product.id}/images/{new_filename}"


class RouteStop(models.Model):
    """
    Parada en una ruta de bus.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        'Product',
        on_delete=models.CASCADE,
        related_name='stops'
    )
    name = models.CharField(max_length=200, help_text="Nombre de la parada")
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    stop_order = models.PositiveSmallIntegerField(
        default=0,
        help_text="Orden de la parada en el recorrido"
    )
    eta_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Tiempo estimado de llegada desde la salida (en minutos)"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['stop_order', 'created_at']
        unique_together = ['product', 'stop_order']

    def __str__(self):
        return f"{self.name} (Parada {self.stop_order} - {self.product.name})"


class Product(models.Model):
    """
    Producto que representa una reserva de ruta de bus Paceito.
    """
    CITY_CHOICES = [
        ('Barranquilla', 'Barranquilla'),
        ('Cartagena', 'Cartagena'),
        ('Santa Marta', 'Santa Marta'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vendor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name="Seller"
    )

    name = models.CharField(max_length=200, help_text="Nombre de la ruta, ej: Ruta Centro-Norte")
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(blank=True, help_text="Descripción del recorrido")

    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Precio por puesto")
    discount_percent = models.PositiveSmallIntegerField(
        default=0,
        help_text="Discount percentage (0–100). E.g. 10 means 10% off."
    )
    currency = models.CharField(
        max_length=3,
        default='COP',
        help_text="ISO 4217 currency code (e.g., 'COP' for Colombian Pesos)"
    )

    stock = models.PositiveIntegerField(default=0, help_text="Puestos disponibles totales")
    is_available = models.BooleanField(default=True)

    # Campos específicos para rutas Paceito
    city = models.CharField(
        max_length=50,
        choices=CITY_CHOICES,
        default='Barranquilla',
        help_text="Ciudad donde opera la ruta"
    )
    route_color = models.CharField(
        max_length=7,
        default='#0bb35e',
        help_text="Color de la ruta en formato hex, ej: #0bb35e"
    )
    boarding_point = models.CharField(
        max_length=200,
        blank=True,
        help_text="Punto de embarque, ej: Terminal Norte"
    )
    dropoff_point = models.CharField(
        max_length=200,
        blank=True,
        help_text="Punto de desembarque, ej: Centro Histórico"
    )
    duration_minutes = models.PositiveIntegerField(
        default=30,
        help_text="Duración estimada del recorrido en minutos"
    )
    departure_times = models.JSONField(
        default=list,
        blank=True,
        help_text="Lista de horarios de salida, ej: ['06:00', '07:30', '09:00']"
    )
    departure_schedule = models.JSONField(
        default=list,
        blank=True,
        help_text="Lista de horarios por fecha, ej: [{'date': '2025-02-01', 'times': ['06:00','08:00']}]"
    )
    route_path = models.JSONField(
        default=list,
        blank=True,
        help_text="Coordenadas del recorrido [{latitude, longitude}, ...]"
    )
    timezone = models.CharField(
        max_length=64,
        default="America/Bogota",
        help_text="Zona horaria principal del recorrido (IANA tz database).",
    )
    operating_days = models.JSONField(
        default=list,
        blank=True,
        help_text="Días activos ['monday','tuesday','wednesday','thursday','friday','saturday','sunday'].",
    )
    operating_hours = models.JSONField(
        default=list,
        blank=True,
        help_text="Ventanas horarias generales [{'label':'AM','start':'05:00','end':'11:00'}].",
    )
    holiday_hours = models.JSONField(
        default=list,
        blank=True,
        help_text="Calendario de excepciones o festivos [{'date':'2024-12-25','enabled':false,'note':'No opera'}].",
    )
    live_latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True,
        help_text="Latitud actual reportada para seguimiento en vivo.",
    )
    live_longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True,
        help_text="Longitud actual reportada para seguimiento en vivo.",
    )
    live_status_note = models.CharField(
        max_length=200,
        blank=True,
        help_text="Observación opcional asociada a la posición en vivo.",
    )
    live_status_updated_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha del último update enviado por conductor/validador.",
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            # ensure unique slug
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)




class RouteOperatingSlot(models.Model):
    """
    Ventanas de operación por día o fecha puntual (festivos, horarios especiales).
    """

    WEEKDAY_CHOICES = [
        ("monday", "Lunes"),
        ("tuesday", "Martes"),
        ("wednesday", "Miércoles"),
        ("thursday", "Jueves"),
        ("friday", "Viernes"),
        ("saturday", "Sábado"),
        ("sunday", "Domingo"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="operating_slots"
    )
    day_of_week = models.CharField(
        max_length=10,
        choices=WEEKDAY_CHOICES,
        blank=True,
        help_text="Día recurrente. Déjalo vacío si es una fecha puntual.",
    )
    specific_date = models.DateField(
        blank=True,
        null=True,
        help_text="Fecha puntual (festivo o excepción).",
    )
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_holiday = models.BooleanField(
        default=False,
        help_text="Marca si corresponde a festivo u horario extraordinario.",
    )
    is_enabled = models.BooleanField(default=True)
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["specific_date", "day_of_week", "start_time"]

    def __str__(self):
        label = (
            self.specific_date.isoformat()
            if self.specific_date
            else dict(self.WEEKDAY_CHOICES).get(self.day_of_week, "Slot")
        )
        return f"{self.product.name} · {label} ({self.start_time} - {self.end_time})"

    def clean(self):
        if not self.day_of_week and not self.specific_date:
            raise ValidationError(
                "Debes definir un día de la semana o una fecha específica."
            )
        if self.day_of_week and self.specific_date:
            raise ValidationError(
                "No puedes definir día semanal y fecha puntual al mismo tiempo."
            )
        if self.start_time >= self.end_time:
            raise ValidationError("La hora de inicio debe ser menor que la final.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class ProductImage(models.Model):
    """
    Multiple images per product.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(upload_to=product_image_path, max_length=500)
    alt_text = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0,
                                                     help_text="Defines ordering of images")
    is_primary = models.BooleanField(default=False, help_text="Primary image for product preview")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', 'display_order', 'uploaded_at']

    def __str__(self):
        return f"Image for {self.product.name} (order {self.display_order})"


# Señales para limpiar archivos huérfanos
@receiver(post_delete, sender=ProductImage)
def delete_product_image_file(sender, instance, **kwargs):
    """
    Elimina el archivo de imagen cuando se borra la instancia de ProductImage.
    """
    if instance.image:
        if os.path.isfile(instance.image.path):
            os.remove(instance.image.path)


@receiver(pre_save, sender=ProductImage)
def delete_old_product_image_on_update(sender, instance, **kwargs):
    """
    Elimina la imagen antigua cuando se actualiza.
    """
    if not instance.pk:
        return
    
    try:
        old_image = ProductImage.objects.get(pk=instance.pk)
    except ProductImage.DoesNotExist:
        return
    
    if old_image.image and old_image.image != instance.image:
        if os.path.isfile(old_image.image.path):
            os.remove(old_image.image.path)
