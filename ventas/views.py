from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime

from .models import Compra
from salas.models import Funcion
from datetime import datetime
from django.utils import timezone


@login_required
def comprar_boleto(request, funcion_id):
    funcion = get_object_or_404(Funcion, id=funcion_id)

    compras_activas = Compra.objects.filter(funcion=funcion, estado='activa')
    boletos_vendidos = sum(compra.cantidad for compra in compras_activas)
    lugares_disponibles = funcion.sala.capacidad - boletos_vendidos

    if request.method == 'POST':
        cantidad = request.POST.get('cantidad')

        try:
            cantidad = int(cantidad)
        except (TypeError, ValueError):
            messages.error(request, 'Ingresa una cantidad válida de boletos.')
            return redirect('comprar_boleto', funcion_id=funcion.id)

        if cantidad <= 0:
            messages.error(request, 'La cantidad debe ser mayor a 0.')
            return redirect('comprar_boleto', funcion_id=funcion.id)

        if cantidad > lugares_disponibles:
            messages.error(request, 'No hay suficientes lugares disponibles.')
            return redirect('comprar_boleto', funcion_id=funcion.id)

        compra = Compra.objects.create(
            usuario=request.user,
            funcion=funcion,
            cantidad=cantidad,
            estado='activa'
        )

        messages.success(request, 'Compra realizada correctamente.')
        return redirect('ver_ticket', compra_id=compra.id)

    return render(request, 'ventas/comprar.html', {
        'funcion': funcion,
        'lugares_disponibles': lugares_disponibles
    })

@login_required
def ver_ticket(request, compra_id):
    compra = get_object_or_404(Compra, id=compra_id, usuario=request.user)
    total = compra.cantidad * compra.funcion.precio
    return render(request, 'ventas/ticket.html', {
        'compra': compra,
        'total': total
    })

@login_required
def mis_boletos(request):
    compras = Compra.objects.filter(usuario=request.user).order_by('-fecha_compra')

    for compra in compras:
        fecha_hora = datetime.combine(compra.funcion.fecha, compra.funcion.hora)
        fecha_hora = timezone.make_aware(fecha_hora)

        if fecha_hora < timezone.now() and compra.estado == 'activa':
            compra.expirada = True
        else:
            compra.expirada = False

    return render(request, 'ventas/mis_boletos.html', {'compras': compras})

@login_required
def cancelar_compra(request, compra_id):
    compra = get_object_or_404(Compra, id=compra_id, usuario=request.user)

    if compra.estado == 'cancelada':
        messages.warning(request, 'Esta compra ya estaba cancelada.')
        return redirect('mis_boletos')

    fecha_hora_funcion = datetime.combine(compra.funcion.fecha, compra.funcion.hora)
    fecha_hora_funcion = timezone.make_aware(fecha_hora_funcion)

    if fecha_hora_funcion < timezone.now():
        messages.error(request, 'No puedes cancelar una función que ya pasó.')
        return redirect('mis_boletos')

    if request.method == 'POST':
        compra.estado = 'cancelada'
        compra.save()

        messages.success(request, 'La compra fue cancelada correctamente.')
        return redirect('mis_boletos')

    return redirect('mis_boletos')