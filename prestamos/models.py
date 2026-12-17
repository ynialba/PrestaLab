from django.conf import settings
from django.db import models
from django.db.models import Q, UniqueConstraint


class Prestamo(models.Model):
    equipo = models.ForeignKey(
        "catalogo.Equipo",
        on_delete=models.PROTECT,
        related_name="prestamos",
    )
    solicitante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="prestamos",
    )
    fecha_prestamo = models.DateTimeField(auto_now_add=True, editable=False)
    fecha_devolucion = models.DateTimeField(null=True, blank=True, default=None)
    observacion = models.TextField(blank=True)

    class Meta:
        constraints = [
            UniqueConstraint(
                fields=["equipo"],
                condition=Q(fecha_devolucion__isnull=True),
                name="prestamo_vigente_unico_por_equipo",
            )
        ]
