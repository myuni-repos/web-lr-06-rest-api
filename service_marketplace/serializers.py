from decimal import Decimal

from rest_framework import serializers

from .models import Category, Order, Service


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "description")


class ServiceSerializer(serializers.ModelSerializer):
    price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal("0.01"))

    class Meta:
        model = Service
        fields = ("id", "category", "provider", "title", "description", "price", "is_active")
        read_only_fields = ("provider",)


class OrderSerializer(serializers.ModelSerializer):
    service = serializers.PrimaryKeyRelatedField(queryset=Service.objects.filter(is_active=True))

    class Meta:
        model = Order
        fields = ("id", "service", "customer", "comment", "status", "created_at")
        read_only_fields = ("customer", "status", "created_at")


class OrderStatusSerializer(serializers.ModelSerializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)

    class Meta:
        model = Order
        fields = ("status",)

    def validate(self, attrs):
        order = self.instance
        user_id = self.context["request"].user.pk
        new_status = attrs.get("status")

        allowed = []
        if order.status == Order.Status.PENDING:
            if user_id == order.customer_id:
                allowed = [Order.Status.CANCELLED]
            elif user_id == order.service.provider_id:
                allowed = [Order.Status.ACCEPTED]
        elif order.status == Order.Status.ACCEPTED and user_id == order.service.provider_id:
            allowed = [Order.Status.COMPLETED]

        if new_status not in allowed:
            raise serializers.ValidationError({"status": "Этот переход недоступен."})
        return attrs

    def update(self, instance, validated_data):
        # Не перезаписываем статус, если другой запрос уже изменил его.
        status = validated_data["status"]
        updated = Order.objects.filter(pk=instance.pk, status=instance.status).update(status=status)
        if not updated:
            raise serializers.ValidationError({"status": "Статус уже изменился. Обновите заказ."})
        instance.status = status
        return instance
