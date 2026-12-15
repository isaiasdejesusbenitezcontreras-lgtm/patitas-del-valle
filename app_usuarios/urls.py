from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views


from . import views

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('login/', views.iniciar_sesion, name='login'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('perfil/', views.perfil, name='perfil'),
    path('mascotas/nueva/', views.nueva_mascota, name='nueva_mascota'),
    path("mascotas/<int:mascota_id>/editar/", views.editar_mascota, name="editar_mascota"),

    #implementacion enviar gmail para ingresar a la cuenta 
    path("activar/<uidb64>/<token>/", views.activar_cuenta, name="activar_cuenta"),


     # Paso 1: Muestra el formulario donde el usuario escribe su correo para pedir el restablecimiento.
    path(
        "recuperar-contrasena/",
        auth_views.PasswordResetView.as_view(
            # Plantilla HTML del formulario de solicitud.
            template_name="app_usuarios/password_reset.html",
            # Plantilla usada para armar el cuerpo del correo con el enlace de recuperación.
            email_template_name="app_usuarios/password_reset_email.html",
            # Plantilla de texto plano para el asunto del correo (debe quedar en una sola línea).
            subject_template_name="app_usuarios/password_reset_subject.txt",
            # Redirige al paso 2 tras enviar el formulario; reverse_lazy espera a que carguen las URLs.
            success_url=reverse_lazy("password_reset_done"),
        ),
        name="password_reset",
    ),
    # Paso 2: Pantalla informativa que confirma que se envió el correo (si la cuenta existe).
    path(
        "recuperar-contrasena/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="app_usuarios/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    # Paso 3: Ruta que abre el enlace del correo; valida uidb64 y token y pide la nueva contraseña.
    path(
        "recuperar-contrasena/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            # Plantilla con el formulario para escribir y confirmar la nueva clave.
            template_name="app_usuarios/password_reset_confirm.html",
            # Si el token es válido y la clave cumple las reglas, redirige al paso 4.
            success_url=reverse_lazy("password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    # Paso 4: Pantalla final que avisa que la contraseña ya se actualizó y permite volver al login.
    path(
        "recuperar-contrasena/completado/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="app_usuarios/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
]