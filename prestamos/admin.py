from django.contrib import admin

from prestamos.models import Prestamo


class PrestamoVigenteFilter(admin.SimpleListFilter):
    title = "estado de devolución"
    parameter_name = "vigente"

    def lookups(self, request, model_admin):
        return (
            ("si", "Vigentes"),
            ("no", "Devueltos"),
        )

    def queryset(self, request, queryset):
        if self.value() == "si":
            return queryset.filter(fecha_devolucion__isnull=True)
        if self.value() == "no":
            return queryset.filter(fecha_devolucion__isnull=False)
        return queryset


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = (
        "equipo",
        "solicitante",
        "fecha_prestamo",
        "fecha_devolucion",
    )
    list_filter = (PrestamoVigenteFilter,)
    search_fields = ("equipo__codigo", "equipo__nombre", "solicitante__username")
    date_hierarchy = "fecha_prestamo"
