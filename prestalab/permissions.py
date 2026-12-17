from rest_framework.permissions import SAFE_METHODS, BasePermission


class EsAdminOEscrituraProhibida(BasePermission):
    """Lectura permitida a cualquier usuario autenticado; escritura solo a is_staff."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_staff


class EsPropietarioOAdmin(BasePermission):
    """Para objetos Prestamo: dueño o administrador."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        return bool(
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_staff
                or obj.solicitante_id == request.user.id
            )
        )
