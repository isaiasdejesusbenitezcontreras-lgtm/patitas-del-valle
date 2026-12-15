# Importa ValidationError, la excepción estándar de Django para reportar datos inválidos.
from django.core.exceptions import ValidationError


# Define un validador personalizado compatible con AUTH_PASSWORD_VALIDATORS de Django.
class SinEspaciosValidator:
    # Método que Django ejecuta al validar una contraseña; recibe también el usuario (opcional).
    def validate(self, password, user=None):
        # Falla si la clave está vacía, si solo tiene espacios/saltos/tabulaciones o si incluye " ".
        if not password or not password.strip() or " " in password:
            # Lanza el error de validación con un mensaje legible y un código identificador único.
            raise ValidationError(
                "La contraseña no puede estar vacía ni contener espacios.",
                code="password_has_spaces",
            )

    # Devuelve el texto de ayuda que Django muestra en formularios o al consultar las reglas de clave.
    def get_help_text(self):
        return "Tu contraseña no debe contener espacios."
