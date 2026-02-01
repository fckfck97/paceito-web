from rest_framework import serializers
from .models import Order, OrderItem, TicketCheckIn

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = '__all__'


class TicketCheckInSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="order_item.name", read_only=True)
    product_id = serializers.CharField(
        source="order_item.product.id", read_only=True
    )
    order_transaction = serializers.CharField(
        source="order_item.order.transaction_id", read_only=True
    )
    vendor_id = serializers.CharField(
        source="order_item.product.vendor.id", read_only=True
    )
    buyer_name = serializers.CharField(source="order_item.order.full_name", read_only=True)
    buyer_phone = serializers.CharField(source="order_item.order.telephone_number", read_only=True)
    pickup_address = serializers.CharField(source="order_item.order.address_line_1", read_only=True)
    pickup_city = serializers.CharField(source="order_item.order.city", read_only=True)
    validated_by_id = serializers.UUIDField(source="validated_by.id", read_only=True, allow_null=True)
    validated_by_name = serializers.CharField(source="validated_by.full_name", read_only=True, allow_null=True)
    validated_by_email = serializers.EmailField(source="validated_by.email", read_only=True, allow_null=True)
    generated_by_id = serializers.UUIDField(source="generated_by.id", read_only=True, allow_null=True)
    generated_by_name = serializers.CharField(source="generated_by.full_name", read_only=True, allow_null=True)
    generated_by_email = serializers.EmailField(source="generated_by.email", read_only=True, allow_null=True)

    class Meta:
        model = TicketCheckIn
        fields = [
            "id",
            "code",
            "deeplink",
            "status",
            "seat_count",
            "seat_numbers",
            "seat_passengers",
            "created_at",
            "validated_at",
            "validated_by_id",
            "validated_by_name",
            "validated_by_email",
            "generated_by_id",
            "generated_by_name",
            "generated_by_email",
            "product_name",
            "product_id",
            "order_transaction",
            "vendor_id",
            "buyer_name",
            "buyer_phone",
            "pickup_address",
            "pickup_city",
        ]
        read_only_fields = fields

class OrderSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()
    tickets = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = '__all__'

    def get_items(self, obj):

        items = OrderItem.objects.filter(order=obj)
        return OrderItemSerializer(items, many=True).data

    def get_tickets(self, obj):
        checkins = TicketCheckIn.objects.filter(order_item__order=obj)
        return TicketCheckInSerializer(checkins, many=True).data
