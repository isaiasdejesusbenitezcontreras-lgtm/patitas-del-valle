import json
import os
from urllib import error, request
from django.conf import settings


def enviar_correo_activacion(destinatario: str, asunto: str, mensaje_texto: str) -> None:
    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    remitente = (
        os.environ.get("RESEND_FROM_EMAIL", "").strip()
        or getattr(settings, "DEFAULT_FROM_EMAIL", "")
        or "Patitas del Valle <onboarding@resend.dev>"
    )

    if not api_key:
        raise RuntimeError("Falta la variable de entorno RESEND_API_KEY.")

    payload = {
        "from": remitente,
        "to": [destinatario],
        "subject": asunto,
        "text": mensaje_texto,
    }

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
        with request.urlopen(req, timeout=10) as resp:
            if resp.status not in (200, 201):
                raise RuntimeError(f"Resend respondió con estado {resp.status}")
    except error.HTTPError as exc:
        detalle = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Error HTTP de Resend ({exc.code}): {detalle}") from exc