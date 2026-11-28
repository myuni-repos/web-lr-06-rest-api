from django.db import transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from rest_framework import mixins, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated, SAFE_METHODS

from .models import Category, Order, Service
from .permissions import IsProviderOrReadOnly
from .serializers import CategorySerializer, OrderSerializer, OrderStatusSerializer, ServiceSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsAdminUser()]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError("Категория связана с услугами.") from error


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsAuthenticated(), IsProviderOrReadOnly()]

    def get_queryset(self):
        user = self.request.user
        visible = Q(is_active=True)
        if user.is_authenticated:
            visible |= Q(provider=user)
        return self.queryset.filter(visible)

    def perform_create(self, serializer):
        serializer.save(provider=self.request.user)

    @transaction.atomic
    def perform_destroy(self, instance):
        # Используем ту же блокировку услуги, что и при оформлении заказа.
        Service.objects.select_for_update().filter(pk=instance.pk).first()
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError("У услуги есть заказы. Вместо удаления деактивируйте её.") from error


class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Order.objects.select_related("service")
    serializer_class = OrderSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return self.queryset.none()
        return self.queryset.filter(Q(customer=user) | Q(service__provider=user))

    def get_serializer_class(self):
        if self.action == "partial_update":
            return OrderStatusSerializer
        return super().get_serializer_class()

    @transaction.atomic
    def perform_create(self, serializer):
        service_id = serializer.validated_data["service"].pk
        service = Service.objects.select_for_update().filter(pk=service_id, is_active=True).first()
        if service is None:
            raise ValidationError({"service": "Услуга больше недоступна."})
        if service.provider_id == self.request.user.pk:
            raise ValidationError({"service": "Нельзя заказать свою услугу."})
        serializer.save(service=service, customer=self.request.user)
