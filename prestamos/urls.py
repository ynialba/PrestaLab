from rest_framework.routers import DefaultRouter

from prestamos.views import PrestamoViewSet


router = DefaultRouter()
router.register("prestamos", PrestamoViewSet, basename="prestamo")

urlpatterns = router.urls
