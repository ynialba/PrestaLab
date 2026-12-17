from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from prestalab.permissions import EsPropietarioOAdmin
from prestamos.models import Prestamo
from prestamos.serializers import PrestamoSerializer


class PrestamoViewSet(viewsets.ModelViewSet):
    serializer_class = PrestamoSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Prestamo.objects.all()
        return Prestamo.objects.filter(solicitante=self.request.user)

    def get_object(self):
        queryset = Prestamo.objects.all()
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        obj = get_object_or_404(
            queryset,
            **{self.lookup_field: self.kwargs[lookup_url_kwarg]},
        )
        self.check_object_permissions(self.request, obj)
        return obj

    def check_object_permissions(self, request, obj):
        super().check_object_permissions(request, obj)
        permission = EsPropietarioOAdmin()
        if not permission.has_object_permission(request, self, obj):
            raise PermissionDenied(
                "No tienes permiso para acceder a este préstamo."
            )

    def perform_create(self, serializer):
        serializer.save(solicitante=self.request.user)

    @action(detail=True, methods=["post"])
    def devolver(self, request, pk=None):
        prestamo = self.get_object()
        if prestamo.fecha_devolucion is not None:
            return Response(
                {"detalle": "Este préstamo ya fue devuelto."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        prestamo.fecha_devolucion = timezone.now()
        prestamo.save(update_fields=["fecha_devolucion"])
        serializer = self.get_serializer(prestamo)
        return Response(serializer.data, status=status.HTTP_200_OK)
