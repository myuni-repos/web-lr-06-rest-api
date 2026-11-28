from rest_framework.routers import SimpleRouter

from .views import CategoryViewSet, OrderViewSet, ServiceViewSet

router = SimpleRouter()
router.register("categories", CategoryViewSet)
router.register("services", ServiceViewSet)
router.register("orders", OrderViewSet)

urlpatterns = router.urls
