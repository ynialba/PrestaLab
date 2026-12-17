from django.contrib import admin

from catalogo.models import Categoria, Equipo


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "categoria", "activo")
    list_filter = ("activo", "categoria")
    search_fields = ("codigo", "nombre")
