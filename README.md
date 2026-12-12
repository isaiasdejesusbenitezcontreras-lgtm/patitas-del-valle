# Patitas del Valle

Aplicación web desarrollada en **Django 5.2** y **Bootstrap 5.3.3** para una tienda de mascotas y agendamiento de citas de servicios en **Cali, Valle del Cauca, Colombia**. Permite que los clientes creen su cuenta y gestionen su perfil y mascotas, exploren el catálogo de productos y servicios (con soporte de video en servicios), compren mediante un carrito en sesión con descuento automático de inventario y agenden o cancelen citas en horarios habilitados, mientras que los administradores gestionan productos, servicios, pedidos y citas desde el panel de administración (**Django Jazzmin**).

## Cómo instalarlo

crear entorno virtual py -3.13 -m venv ev_entorno o python3.13 -m venv ev_entorno

ACTIVAR ENTORNO VIRTUAL  ev_entrono\Script\Activate
Con tu entorno virtual (`ev_entorno`) activado en PowerShell dentro de `C:\proyecto_patitas`:

```powershell
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver