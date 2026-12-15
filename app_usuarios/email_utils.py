import json
import os
from urllib import error, request
from django.conf import settings


def enviar_correo_activacion(destinatario: str, asunto: str, mensaje_texto: str) -> None:
    """Envía un correo de activación en texto plano usando la API de Brevo."""
    # Lee la clave de la API desde las variables de entorno y quita espacios sobrantes
    api_key = os.environ.get("BREVO_API_KEY", "").strip()

    # Define el correo remitente verificado en Brevo
    remitente_email = (
        os.environ.get("BREVO_FROM_EMAIL", "").strip()
        or getattr(settings, "DEFAULT_FROM_EMAIL", "")
        or "ramitosandres74@gmail.com"
    )

    # Detiene la ejecución si no se configuró la clave de la API
    if not api_key:
        raise RuntimeError("Falta la variable de entorno BREVO_API_KEY.")

    # Prepara el cuerpo del correo en el formato que espera Brevo
    payload = {
        "sender": {
            "name": "Patitas del Valle",
            "email": remitente_email,
        },
        "to": [{"email": destinatario}],  # Brevo espera una lista de objetos con "email"
        "subject": asunto,
        "textContent": mensaje_texto,
    }

    # Construye la URL completa del endpoint transaccional de Brevo
    host = "api" + "." + "brevo" + "." + "com"
    url_brevo = f"https://{host}/v3/smtp/email"

    # Construye la petición HTTP POST codificando el JSON a bytes UTF-8
    req = request.Request(
        url_brevo,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "PatitasDelValle/1.0",
        },
        method="POST",
    )

    try:
        # Envía la petición con un tiempo máximo de espera de 10 segundos
        with request.urlopen(req, timeout=10) as resp:
            # Brevo suele responder con estado 201 (Created) al aceptar el envío
            if resp.status not in (200, 201, 202):
                raise RuntimeError(f"Brevo respondió con estado {resp.status}")
    except error.HTTPError as exc:
        # Lee el mensaje de error devuelto por Brevo sin fallar por caracteres inválidos
        detalle = exc.read().decode("utf-8", errors="replace")
        # Lanza un error más claro conservando la excepción original
        raise RuntimeError(f"Error HTTP de Brevo ({exc.code}): {detalle}") from exc

from django.core.mail.backends.base import BaseEmailBackend


class BrevoAPIBackend(BaseEmailBackend):
    """Permite que PasswordResetView y send_mail() usen la API HTTP de Brevo."""

    def send_messages(self, email_messages):
        enviados = 0
        for mensaje in email_messages:
            for destinatario in mensaje.to:
                try:
                    enviar_correo_activacion(
                        destinatario=destinatario,
                        asunto=mensaje.subject,
                        mensaje_texto=mensaje.body,
                    )
                    enviados += 1
                except Exception:
                    if not self.fail_silently:
                        raise
        return enviados
