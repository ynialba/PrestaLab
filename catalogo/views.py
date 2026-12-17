from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from catalogo.models import Categoria, Equipo
from catalogo.serializers import CategoriaSerializer, EquipoSerializer
from prestalab.permissions import EsAdminOEscrituraProhibida


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.order_by("nombre")
    serializer_class = CategoriaSerializer
    permission_classes = [IsAuthenticated, EsAdminOEscrituraProhibida]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detalle": "La categoría tiene equipos asociados y no puede eliminarse."},
                status=status.HTTP_409_CONFLICT,
            )


class EquipoViewSet(viewsets.ModelViewSet):
    queryset = Equipo.objects.order_by("nombre")
    serializer_class = EquipoSerializer
    permission_classes = [IsAuthenticated, EsAdminOEscrituraProhibida]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {
                    "detalle": (
                        "El equipo tiene préstamos registrados; márcalo como "
                        "inactivo para conservar el historial."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )
