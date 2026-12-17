from rest_framework import serializers

from catalogo.models import Equipo
from prestamos.models import Prestamo


class PrestamoSerializer(serializers.ModelSerializer):
    equipo = serializers.PrimaryKeyRelatedField(
        queryset=Equipo.objects.all(),
        error_messages={
            "does_not_exist": "El equipo seleccionado no existe.",
            "incorrect_type": "El identificador del equipo no es válido.",
        },
    )

    class Meta:
        model = Prestamo
        fields = [
            "id",
            "equipo",
            "solicitante",
            "fecha_prestamo",
            "fecha_devolucion",
            "observacion",
        ]
        read_only_fields = [
            "solicitante",
            "fecha_prestamo",
            "fecha_devolucion",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance is not None:
            self.fields["equipo"].read_only = True

    def validate(self, attrs):
        if self.instance is not None:
            return attrs

        equipo = attrs.get("equipo")
        if equipo is None or not Equipo.objects.filter(pk=equipo.pk).exists():
            raise serializers.ValidationError(
                {"equipo": "El equipo seleccionado no existe."}
            )
        if not equipo.activo:
            raise serializers.ValidationError(
                {"equipo": "El equipo seleccionado está inactivo y no puede prestarse."}
            )
        if Prestamo.objects.filter(
            equipo=equipo,
            fecha_devolucion__isnull=True,
        ).exists():
            raise serializers.ValidationError(
                {"equipo": "El equipo seleccionado ya tiene un préstamo vigente."}
            )
        return attrs
