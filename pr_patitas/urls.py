from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from . import views

admin.site.site_header = "Administración de Patitas"
admin.site.site_title = "Administración de Patitas"
admin.site.index_title = "Panel de Administración de Patitas"




urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='inicio'),
    path('catalogo/', include('app_catalogo.urls')),
    path('agenda/', include('app_agenda.urls')),
    path('pedidos/', include('app_pedidos.urls')),
    path('usuarios/', include('app_usuarios.urls')),
    path('perfil/', views.perfil, name='perfil'),
    path('tienda/', include('app_pedidos.urls')),
    
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)