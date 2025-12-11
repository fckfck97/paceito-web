# apps/product/admin.py

from django.contrib import admin
from .models import Product, ProductImage, RouteOperatingSlot
from unfold.admin import ModelAdmin

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = (
        'image',
        'alt_text',
        'display_order',
        'uploaded_at',
    )
    readonly_fields = ('uploaded_at',)
    ordering = ('display_order', 'uploaded_at')


class RouteOperatingSlotInline(admin.TabularInline):
    model = RouteOperatingSlot
    extra = 0
    fields = (
        "day_of_week",
        "specific_date",
        "start_time",
        "end_time",
        "is_holiday",
        "is_enabled",
        "notes",
    )
    ordering = ("specific_date", "day_of_week", "start_time")


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    inlines = [RouteOperatingSlotInline, ProductImageInline]

    list_display = (
        'name',
        'city',
        'price',
        'stock',
        'is_available',
        'created_at',
    )
    list_filter = (
        'city',
        'is_available',
        'vendor',
    )
    search_fields = (
        'name',
        'vendor__email',
    )
    ordering = ('-created_at',)
    readonly_fields = (
        'created_at',
        'updated_at',
    )

    fieldsets = (
        ('Información Básica', {
            'fields': (
                'name',
                'description',
                'city',
                'vendor',
            )
        }),
        ('Precios y Disponibilidad', {
            'fields': (
                'price',
                'currency',
                'stock',
                'is_available',
            )
        }),
        ('Detalles de la Ruta', {
            'fields': (
                'boarding_point',
                'dropoff_point',
                'duration_minutes',
                'route_color',
                'departure_times',
                'operating_days',
                'operating_hours',
                'holiday_hours',
                'route_path',
                'timezone',
            )
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at'),
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(vendor=request.user)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.vendor = request.user
        super().save_model(request, obj, form, change)

    def get_readonly_fields(self, request, obj=None):
        # impide cambiar el vendor si no es superuser
        if request.user.is_superuser:
            return super().get_readonly_fields(request, obj)
        return ('created_at', 'updated_at', 'vendor')


@admin.register(ProductImage)
class ProductImageAdmin(ModelAdmin):
    list_display = (
        'product',
        'display_order',
        'uploaded_at',
    )
    search_fields = ('product__name',)
    ordering = ('display_order', 'uploaded_at')
    readonly_fields = ('uploaded_at',)

    fieldsets = (
        (None, {
            'fields': (
                'product',
                'image',
                'alt_text',
                'display_order',
            )
        }),
        ('Important dates', {
            'fields': ('uploaded_at',),
        }),
    )


@admin.register(RouteOperatingSlot)
class RouteOperatingSlotAdmin(ModelAdmin):
    list_display = (
        "product",
        "day_of_week",
        "specific_date",
        "start_time",
        "end_time",
        "is_holiday",
        "is_enabled",
    )
    list_filter = ("day_of_week", "is_holiday", "is_enabled", "product__city")
    search_fields = ("product__name", "product__vendor__email")
    ordering = ("specific_date", "day_of_week", "start_time")
