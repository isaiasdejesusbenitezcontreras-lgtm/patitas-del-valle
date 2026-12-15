from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from app_usuarios.permisos import crear_roles, solo_administradores

from .models import Categoria, Producto, Servicio


def lista_productos(request):
    productos = Producto.objects.filter(disponible=True).select_related("categoria")
    categorias = Categoria.objects.all()

    categoria_id = request.GET.get("categoria", "")
    busqueda = request.GET.get("q", "").strip()

    if categoria_id.isdigit():
        productos = productos.filter(categoria_id=int(categoria_id))
    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda)
    if request.GET.get("economicos") == "1":
        productos = productos.filter(precio__lt=50000)

    contexto = {
        "productos": productos,
        "categorias": categorias,
        "categoria_id": categoria_id,
        "busqueda": busqueda,
    }
    return render(request, "app_catalogo/productos.html", contexto)


def detalle_producto(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    return render(request, "app_catalogo/producto_detalle.html", {"producto": producto})


def lista_servicios(request):
    servicios = Servicio.objects.filter(activo=True)
    return render(request, "app_catalogo/servicios.html", {"servicios": servicios})


@login_required
@solo_administradores
def inicializar(request):
    """Carga datos de ejemplo (categorías, productos y servicios) y crea los roles.

    Es seguro ejecutarla varias veces: usa get_or_create, así que no duplica registros.
    """
    crear_roles()

    categorias = {}
    for nombre, descripcion in [
        ("Alimento", "Concentrados y snacks para perros y gatos"),
        ("Juguetes", "Diversión para todas las edades"),
        ("Accesorios", "Collares, correas, camas y transportadoras"),
        ("Higiene", "Shampoo, cepillos y cuidado diario"),
    ]:
        categoria, _ = Categoria.objects.get_or_create(nombre=nombre, defaults={"descripcion": descripcion})
        categorias[nombre] = categoria

    productos = [
        ("Desparasitante interno amplio espectro", "Alimento", 22000, 25, "Tableta oral para control de parásitos gastrointestinales en perros."),
        ("Suplemento vitamínico en pasta 100 g", "Alimento", 46000, 18, "Refuerzo nutricional para gatos en crecimiento o recuperación."),
        ("Probiótico digestivo veterinario x 10 sobres", "Alimento", 38000, 40, "Apoya la flora intestinal tras diarreas o uso de antibióticos."),
        ("Antipulgas y antigarrapatas masticable", "Juguetes", 52000, 60, "Protección oral mensual contra pulgas y garrapatas."),
        ("Pipeta antiparasitaria tópica para gato", "Juguetes", 34000, 3, "Aplicación en el lomo para control de parásitos externos."),
        ("Spray repelente dermatológico 250 ml", "Juguetes", 29000, 0, "Fórmula veterinaria para prevenir picaduras de insectos."),
        ("Collar isabelino ajustable talla M", "Accesorios", 24000, 35, "Evita el lamido de heridas y suturas después de cirugía."),
        ("Termómetro digital veterinario flexible", "Accesorios", 36000, 12, "Lectura rápida de temperatura rectal para perros y gatos."),
        ("Botiquín básico de primeros auxilios", "Accesorios", 89000, 4, "Incluye gasas estériles, vendas cohesivas y suero fisiológico."),
        ("Shampoo medicado con clorhexidina 250 ml", "Higiene", 44000, 22, "Apoyo dermatológico para infecciones bacterianas o por hongos."),
        ("Limpiador ótico veterinario 120 ml", "Higiene", 32000, 30, "Solución suave para disolver cerumen y prevenir otitis."),
        ("Solución antiséptica para heridas 120 ml", "Higiene", 26000, 15, "Limpieza indolora de raspones y curaciones posoperatorias."),

    ]
    for nombre, categoria, precio, stock, descripcion in productos:
        Producto.objects.get_or_create(
            nombre=nombre,
            defaults={
                "categoria": categorias[categoria],
                "precio": precio,
                "stock": stock,
                "descripcion": descripcion,
            },
        )

    servicios = [
        ("Baño medicado dermatológico canino", "PELUQUERIA", 75000, 90, "Baño terapéutico con shampoo recetado, secado suave y corte de uñas."),
        ("Limpieza ótica y corte de uñas felino", "PELUQUERIA", 45000, 60, "Higiene de oídos, despeje sanitario y recorte de uñas bajo manejo tranquilo."),
        ("Consulta veterinaria general", "VETERINARIA", 70000, 30, "Examen físico completo, diagnóstico inicial y plan de tratamiento."),
        ("Vacunación y desparasitación", "VETERINARIA", 60000, 30, "Aplicación según el esquema sanitario recomendado por el médico."),
        ("Control posoperatorio y curación", "PASEO", 40000, 60, "Revisión de suturas, limpieza de herida y seguimiento de recuperación."),
    ]
    for nombre, tipo, precio, duracion, descripcion in servicios:
        Servicio.objects.get_or_create(
            nombre=nombre,
            defaults={"tipo": tipo, "precio": precio, "duracion_minutos": duracion, "descripcion": descripcion},
        )

    messages.success(request, "Datos de ejemplo cargados y roles creados correctamente.")
    return redirect("lista_productos")
