from django.apps import apps
from rest_framework import serializers

from catalogo.models import Categoria, Equipo


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = "__all__"


class EquipoSerializer(serializers.ModelSerializer):
    categoria = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(),
    )
    disponible = serializers.SerializerMethodField()

    class Meta:
        model = Equipo
        fields = [
            "id",
            "codigo",
            "nombre",
            "categoria",
            "descripcion",
            "activo",
            "disponible",
        ]

    def get_disponible(self, obj):
        Prestamo = apps.get_model("prestamos", "Prestamo")
        vigente = Prestamo.objects.filter(
            equipo=obj,
            fecha_devolucion__isnull=True,
        ).exists()
        return obj.activo and not vigente
