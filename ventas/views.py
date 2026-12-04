
from datetime import datetime

from barcode import Code128
from barcode.writer import SVGWriter

from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum
from django.http import Http404, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Compra
from salas.models import Funcion


def esta_expirada(compra):
    fecha = datetime.combine(
        compra.funcion.fecha,
        compra.funcion.hora
    )
    fecha = timezone.make_aware(
        fecha,
        timezone.get_current_timezone()
    )
    return fecha < timezone.now()


def obtener_compra(request, compra_id):
    compra = get_object_or_404(
        Compra.objects.select_related(
            'funcion__pelicula',
            'funcion__sala',
            'usuario'
        ),
        id=compra_id
    )

    
    if request.user.is_authenticated:
        if compra.usuario_id == request.user.id:
            return compra

    
    compras_invitado = request.session.get(
        'compras_invitado', []
    )

    if (compra.usuario_id is None
            and compra.id in compras_invitado):
        return compra

    raise Http404('No tienes acceso a esta compra')


def lugares_disponibles(funcion):
    vendidos = Compra.objects.filter(
        funcion=funcion,
        estado='activa'
    ).aggregate(
        total=Sum('cantidad')
    )['total'] or 0

    return max(0, funcion.sala.capacidad - vendidos)


def comprar_boleto(request, funcion_id):
    funcion = get_object_or_404(
        Funcion.objects.select_related('pelicula', 'sala'),
        id=funcion_id
    )

    if request.method == 'POST':
        try:
            cantidad = int(request.POST.get('cantidad', ''))
        except (TypeError, ValueError):
            messages.error(request, 'Cantidad no valida')
            return redirect(
                'comprar_boleto', funcion_id=funcion_id
            )

        if cantidad <= 0:
            messages.error(
                request, 'La cantidad debe ser mayor a cero'
            )
            return redirect(
                'comprar_boleto', funcion_id=funcion_id
            )

        with transaction.atomic():
            funcion = Funcion.objects.select_for_update().get(
                id=funcion_id
            )

            disponibles = lugares_disponibles(funcion)

            if cantidad > disponibles:
                messages.error(
                    request, 'No hay lugares suficientes'
                )
                return redirect(
                    'comprar_boleto', funcion_id=funcion_id
                )

            compra = Compra.objects.create(
                usuario=(
                    request.user
                    if request.user.is_authenticated
                    else None
                ),
                funcion=funcion,
                cantidad=cantidad,
                estado='activa'
            )

        
        if not request.user.is_authenticated:
            compras = request.session.get('compras_invitado', [])
            compras.append(compra.id)
            request.session['compras_invitado'] = compras

        messages.success(
            request, 'Compra realizada correctamente'
        )

        return redirect(
            'ver_ticket', compra_id=compra.id
        )

    return render(request, 'ventas/comprar.html', {
        'funcion': funcion,
        'lugares_disponibles': lugares_disponibles(funcion)
    })


def ver_ticket(request, compra_id):
    compra = obtener_compra(request, compra_id)
    total = compra.cantidad * compra.funcion.precio

    vigente = (
        compra.estado == 'activa'
        and not esta_expirada(compra)
    )

    return render(request, 'ventas/ticket.html', {
        'compra': compra,
        'total': total,
        'codigo_vigente': vigente
    })


def mis_boletos(request):
    ids_invitado = request.session.get(
        'compras_invitado', []
    )

    if request.user.is_authenticated:
        compras = Compra.objects.filter(
            Q(usuario=request.user) |
            Q(
                id__in=ids_invitado,
                usuario__isnull=True
            )
        )
    else:
        compras = Compra.objects.filter(
            id__in=ids_invitado,
            usuario__isnull=True
        )

    compras = compras.select_related(
        'funcion__pelicula',
        'funcion__sala'
    ).order_by('-fecha_compra')

    for compra in compras:
        compra.expirada = esta_expirada(compra)

    return render(request, 'ventas/mis_boletos.html', {
        'compras': compras
    })


def codigo_barras(request, compra_id):
    compra = obtener_compra(request, compra_id)

    if compra.estado != 'activa' or esta_expirada(compra):
        raise Http404('Codigo no vigente')

    codigo = str(compra.codigo).replace(
        '-', ''
    ).upper()

    barras = Code128(
        codigo,
        writer=SVGWriter()
    )

    imagen = barras.render({
        'write_text': False,
        'module_height': 15
    })

    respuesta = HttpResponse(
        imagen,
        content_type='image/svg+xml'
    )
    respuesta['Cache-Control'] = 'private, no-store'

    return respuesta


@require_POST
def cancelar_compra(request, compra_id):
    compra = obtener_compra(request, compra_id)

    if compra.estado == 'cancelada':
        messages.warning(
            request, 'Esta compra ya esta cancelada'
        )
        return redirect('mis_boletos')

    if esta_expirada(compra):
        messages.error(
            request, 'La funcion ya paso'
        )
        return redirect('mis_boletos')

    compra.estado = 'cancelada'
    compra.save(update_fields=['estado'])

    messages.success(
        request, 'Compra cancelada correctamente'
    )

    return redirect('mis_boletos')
