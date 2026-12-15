from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils.http import url_has_allowed_host_and_scheme
from django.shortcuts import render, redirect , get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from django.db import transaction
from .email_utils import enviar_correo_activacion

from .models import Mascota, Perfil
from .permisos import crear_roles

CAMPOS_REGISTRO = ('username', 'first_name', 'last_name', 'email','email2', 'telefono', 'direccion', 'barrio')

def validar_registro(datos, password, password2):
    errores = []

    if not datos["username"]:
        errores.append("El nombre de usuario es obligatorio.")
    elif len(datos["username"]) < 2:
        errores.append("El nombre de usuario debe tener mas de 2 letras.")
    elif User.objects.filter(username__iexact=datos["username"]).exists():
        errores.append("El nombre de usuario ya está en uso.")

    if not datos["first_name"]:
        errores.append("El nombre es obligatorio.")

    correo = datos["email"].strip().lower()
    correo2 = datos["email2"].strip().lower()

    if not correo:
        errores.append("El correo electrónico es obligatorio.")
    elif "@" not in correo or "." not in correo.split("@")[-1]:
        errores.append("El correo electrónico no es válido.")
    elif correo != correo2:
        errores.append("Los correos electrónicos no coinciden.")
    elif User.objects.filter(email__iexact=correo).exists():
        errores.append("Ya existe una cuenta con ese correo electrónico.")

    if not datos["telefono"]:
        errores.append("El teléfono es obligatorio.")
    elif not datos["telefono"].isdigit():
        errores.append("El teléfono debe contener solo números.")
    elif len(datos["telefono"]) != 10:
        errores.append("El teléfono debe tener 10 dígitos.")

   
    direccion = datos["direccion"]
    if not direccion:
        errores.append("La dirección es obligatoria.")
    elif len(direccion) < 8:
        errores.append("La dirección debe ser más completa (mínimo 8 caracteres).")
    elif not any(c.isalpha() for c in direccion):
        errores.append("Ingresa una dirección válida (ejemplo: Calle 10 # 25-30).")
   

    if not password or not password.strip():
        errores.append("La contraseña no puede estar vacía ni contener solo espacios.")
    elif " " in password:
        errores.append("La contraseña no debe contener espacios.")
    elif password != password2:
        errores.append("Las contraseñas no coinciden.")
    else:
        try:
            validate_password(password)
        except ValidationError as error:
            errores.extend(error.messages)

    return errores

def registro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in CAMPOS_REGISTRO}
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")
        errores = validar_registro(datos, password, password2)

        if not errores:
            correo_limpio = datos["email"].strip().lower()

            with transaction.atomic():
                usuario = User.objects.create_user(
                    username=datos["username"],
                    email=correo_limpio,
                    password=password,
                    first_name=datos["first_name"],
                    last_name=datos["last_name"],
                    is_active=False,
                )
                Perfil.objects.create(
                    usuario=usuario,
                    telefono=datos["telefono"],
                    direccion=datos["direccion"],
                    barrio=datos["barrio"],
                )
                cliente, _ = crear_roles()
                usuario.groups.add(cliente)
            
                # Convierte el ID del usuario a bytes y luego a Base64 seguro para usar en la URL.
                uid = urlsafe_base64_encode(force_bytes(usuario.pk))
                # Genera un token temporal y firmado ligado al usuario (caduca al activar o cambiar datos clave).
                token = default_token_generator.make_token(usuario)
                # Construye la ruta relativa usando el nombre de URL "activar_cuenta" y sus parámetros.
                ruta = reverse("activar_cuenta", kwargs={"uidb64": uid, "token": token})
                # Agrega el protocolo y dominio actuales (http/https + host) para formar la URL completa del correo.
                enlace_activacion = request.build_absolute_uri(ruta)

                # Arma el texto plano del correo uniendo varias líneas entre paréntesis.
                cuerpo_correo = (
                    f"Hola {usuario.first_name},\n\n"
                    "Gracias por registrarte en Patitas del Valle. "
                    "Para activar tu cuenta y confirmar que este es tu correo, haz clic en el siguiente enlace:\n\n"
                    f"{enlace_activacion}\n\n"
                    "Si no creaste esta cuenta, puedes ignorar este mensaje."
                )

                # Intenta enviar el correo sin romper el registro si el servicio de correo falla.
                try:
                    # Llama a la función auxiliar encargada de enviar el correo de activación.
                    enviar_correo_activacion(
                        destinatario=correo_limpio,
                        asunto="Confirma tu correo — Patitas del Valle",
                        mensaje_texto=cuerpo_correo,
                    )
                    # Si no hubo errores al enviar, guarda un mensaje de éxito para la siguiente página.
                    messages.success(
                        request,
                        "Te enviamos un enlace de confirmación a tu correo electrónico. Ábrelo para activar tu cuenta.",
                    )
                # Si ocurre cualquier excepción durante el envío, la captura en "e" para evitar un error 500.
                except Exception as e:
                    # Avisa al usuario que la cuenta sí quedó creada, incluyendo el detalle del error capturado.
                    messages.warning(
                        request,
                        f"Tu cuenta fue creada, pero no se pudo enviar el correo de confirmación ({e}).",
                    )
            return redirect("login")

    return render(request, "app_usuarios/registro.html", {"errores": errores, "datos": datos})


def activar_cuenta(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        usuario = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        usuario = None

    if usuario is not None and not usuario.is_active and default_token_generator.check_token(usuario, token):
        usuario.is_active = True
        usuario.save(update_fields=["is_active"])
        login(request, usuario)
        messages.success(request, f"¡Correo verificado! Bienvenido(a), {usuario.first_name}.")
        return redirect("inicio")

    messages.error(request, "El enlace de verificación no es válido o ya fue utilizado.")
    return redirect("login")

def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    siguiente = request.POST.get("next") or request.GET.get("next", "")
    error = None

    if request.method == "POST":
        usuario = authenticate(
            request,
            username=request.POST.get("username", "").strip(),
            password=request.POST.get("password", ""),
            email=request.POST.get("email","").strip()
        )
        if usuario is not None:
            login(request, usuario)
            messages.success(request, f"Hola de nuevo, {usuario.first_name or usuario.username}.")
            destino_seguro = url_has_allowed_host_and_scheme(
                siguiente, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            )
            if siguiente and destino_seguro:
                return redirect(siguiente)
            return redirect("inicio")
        error = "Usuario o contraseña incorrectos."

    return render(request, "app_usuarios/login.html", {"error": error, "siguiente": siguiente})

@require_POST
def cerrar_sesion(request):
    logout(request)
    messages.info(request, "Su sesión se cerró correctamente.")
    return redirect("inicio")

@login_required
def perfil(request):
    perfil_cliente, _ = Perfil.objects.get_or_create(usuario=request.user)
    mascotas = Mascota.objects.filter(propietario=request.user)
    return render(request, "app_usuarios/perfil.html", {"perfil": perfil_cliente, "mascotas": mascotas})


@login_required
def nueva_mascota(request):
    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in ("nombre", "especie", "raza", "edad_anios")}
        especies_validas = [codigo for codigo, _ in Mascota.ESPECIES]

        if not datos["nombre"]:
            errores.append("El nombre de la mascota es obligatorio.")
        if datos["especie"] not in especies_validas:
            errores.append("Seleccione una especie válida.")
        if not datos["edad_anios"].isdigit() or int(datos["edad_anios"]) > 40:
            errores.append("La edad debe ser un número entero entre 0 y 40.")

        if not errores:
            Mascota.objects.create(
                propietario=request.user,
                nombre=datos["nombre"],
                especie=datos["especie"],
                raza=datos["raza"],
                edad_anios=int(datos["edad_anios"]),
            )
            messages.success(request, f"{datos['nombre']} fue registrado(a) correctamente.")
            return redirect("perfil")

    return render(
        request,
        "app_usuarios/mascota_form.html",
        {"errores": errores, "datos": datos, "especies": Mascota.ESPECIES},
    )

@login_required
def editar_mascota(request, mascota_id):
    mascota = get_object_or_404(Mascota, pk=mascota_id, propietario=request.user)
    errores = []
    datos = {
        "nombre": mascota.nombre,
        "especie": mascota.especie,
        "raza": mascota.raza,
        "edad_anios": str(mascota.edad_anios),
    }

    if request.method == "POST":
        datos = {
            campo: request.POST.get(campo, "").strip()
            for campo in ("nombre", "especie", "raza", "edad_anios")
        }
        especies_validas = [codigo for codigo, _ in Mascota.ESPECIES]

        if not datos["nombre"]:
            errores.append("El nombre de la mascota es obligatorio.")
        if datos["especie"] not in especies_validas:
            errores.append("Seleccione una especie válida.")
        if not datos["edad_anios"].isdigit() or int(datos["edad_anios"]) > 40:
            errores.append("La edad debe ser un número entero entre 0 y 40.")

        if not errores:
            mascota.nombre = datos["nombre"]
            mascota.especie = datos["especie"]
            mascota.raza = datos["raza"]
            mascota.edad_anios = int(datos["edad_anios"])
            mascota.save()
            messages.success(request, f"{mascota.nombre} fue actualizado(a) correctamente.")
            return redirect("perfil")

    return render(
        request,
        "app_usuarios/mascota_form.html",
        {
            "errores": errores,
            "datos": datos,
            "especies": Mascota.ESPECIES,
            "mascota": mascota,
            "editando": True,
        },
    )

