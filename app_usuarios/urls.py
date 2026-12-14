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
    path("activar/<uidb64>/<token>/", views.activar_cuenta, name="activar_cuenta"),
    path(
        "recuperar-contrasena/",
        auth_views.PasswordResetView.as_view(
            template_name="app_usuarios/password_reset.html",
            email_template_name="app_usuarios/password_reset_email.html",
            subject_template_name="app_usuarios/password_reset_subject.txt",
            success_url=reverse_lazy("password_reset_done"),
        ),
        name="password_reset",
    ),
    path(
        "recuperar-contrasena/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="app_usuarios/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    path(
        "recuperar-contrasena/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="app_usuarios/password_reset_confirm.html",
            success_url=reverse_lazy("password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    path(
        "recuperar-contrasena/completado/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="app_usuarios/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
]