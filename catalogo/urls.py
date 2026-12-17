from rest_framework.routers import DefaultRouter

from catalogo.views import CategoriaViewSet, EquipoViewSet


router = DefaultRouter()
router.register("categorias", CategoriaViewSet, basename="categoria")
router.register("equipos", EquipoViewSet, basename="equipo")

urlpatterns = router.urls
