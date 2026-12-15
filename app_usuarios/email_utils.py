import json
import os
from urllib import error, request
from django.conf import settings


def enviar_correo_activacion(destinatario: str, asunto: str, mensaje_texto: str) -> None:
    """Envía un correo de activación en texto plano usando la API de Resend."""
    # Lee la clave de la API desde las variables de entorno y quita espacios sobrantes
    api_key = os.environ.get("RESEND_API_KEY", "").strip()

    # Define el remitente usando el primer valor disponible:
    # 1. Variable de entorno RESEND_FROM_EMAIL
    # 2. Configuración DEFAULT_FROM_EMAIL de Django
    # 3. Dirección de prueba por defecto de Resend
    remitente = (
        os.environ.get("RESEND_FROM_EMAIL", "").strip()
        or getattr(settings, "DEFAULT_FROM_EMAIL", "")
        or "Patitas del Valle <onboarding@resend.dev>"
    )

    # Detiene la ejecución si no se configuró la clave de la API
    if not api_key:
        raise RuntimeError("Falta la variable de entorno RESEND_API_KEY.")

    # Prepara el cuerpo del correo en el formato que espera Resend
    payload = {
        "from": remitente,
        "to": [destinatario],  # Resend espera una lista de destinatarios
        "subject": asunto,
        "text": mensaje_texto,
    }

    # Construye la petición HTTP POST codificando el JSON a bytes UTF-8
    req = request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "PatitasDelValle/1.0",
        },
        method="POST",
    )

    try:
        # Envía la petición con un tiempo máximo de espera de 10 segundos
        with request.urlopen(req, timeout=10) as resp:
            # Verifica que la API haya aceptado la solicitud
            if resp.status not in (200, 201):
                raise RuntimeError(f"Resend respondió con estado {resp.status}")
    except error.HTTPError as exc:
        # Lee el mensaje de error devuelto por Resend sin fallar por caracteres inválidos
        detalle = exc.read().decode("utf-8", errors="replace")
        # Lanza un error más claro conservando la excepción original
        raise RuntimeError(f"Error HTTP de Resend ({exc.code}): {detalle}") from exc
