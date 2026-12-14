from django.core.exceptions import ValidationError


class SinEspaciosValidator:
    def validate(self, password, user=None):
        if not password or not password.strip() or " " in password:
            raise ValidationError(
                "La contraseña no puede estar vacía ni contener espacios.",
                code="password_has_spaces",
            )

    def get_help_text(self):
        return "Tu contraseña no debe contener espacios."