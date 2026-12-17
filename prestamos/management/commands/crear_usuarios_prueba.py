import os

from django.contrib.auth import get_user_model, password_validation
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = (
        "Crea admin, usuario1 y usuario2. Requiere PRESTALAB_ADMIN_PASSWORD; "
        "las contraseñas de usuarios opcionales se configuran con "
        "PRESTALAB_USUARIO1_PASSWORD y PRESTALAB_USUARIO2_PASSWORD."
    )

    def handle(self, *args, **options):
        admin_password = os.environ.get("PRESTALAB_ADMIN_PASSWORD")
        if not admin_password:
            raise CommandError(
                "Define PRESTALAB_ADMIN_PASSWORD en el entorno antes de "
                "crear el superusuario admin."
            )

        User = get_user_model()
        users = (
            ("admin", True, True, admin_password),
            (
                "usuario1",
                False,
                False,
                os.environ.get("PRESTALAB_USUARIO1_PASSWORD"),
            ),
            (
                "usuario2",
                False,
                False,
                os.environ.get("PRESTALAB_USUARIO2_PASSWORD"),
            ),
        )

        with transaction.atomic():
            for username, is_staff, is_superuser, password in users:
                user, created = User.objects.get_or_create(
                    username=username,
                    defaults={
                        "is_staff": is_staff,
                        "is_superuser": is_superuser,
                    },
                )
                changed_fields = []
                if user.is_staff != is_staff:
                    user.is_staff = is_staff
                    changed_fields.append("is_staff")
                if user.is_superuser != is_superuser:
                    user.is_superuser = is_superuser
                    changed_fields.append("is_superuser")

                if password:
                    password_validation.validate_password(password, user)
                    user.set_password(password)
                    changed_fields.append("password")
                elif created:
                    user.set_unusable_password()
                    changed_fields.append("password")

                if changed_fields:
                    user.save(update_fields=changed_fields)

                if created:
                    result = "creado"
                else:
                    result = "verificado"
                self.stdout.write(f"Usuario {username}: {result}.")

                if not password and username != "admin":
                    self.stdout.write(
                        f"  Sin contraseña utilizable; configura "
                        f"PRESTALAB_{username.upper()}_PASSWORD para "
                        "habilitar el acceso."
                    )
