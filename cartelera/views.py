
from django.shortcuts import render
from django.db.models import Prefetch

from .models import Pelicula
from salas.models import Sala, Funcion


def lista_peliculas(request):

    
    nombre = request.GET.get('nombre', '').strip()
    clasificacion = request.GET.get('clasificacion', '').strip()
    sala = request.GET.get('sala', '').strip()

    sala_seleccionada = int(sala) if sala.isdigit() else None

    
    peliculas = Pelicula.objects.filter(activa=True)

   
    funciones = Funcion.objects.select_related(
        'sala'
    ).order_by('fecha', 'hora')

    
    if nombre:
        peliculas = peliculas.filter(
            titulo__icontains=nombre
        )

   
    if clasificacion:
        peliculas = peliculas.filter(
            clasificacion=clasificacion
        )

    
    if sala_seleccionada is not None:
        peliculas = peliculas.filter(
            funciones_sala__sala_id=sala_seleccionada
        )

        funciones = funciones.filter(
            sala_id=sala_seleccionada
        )

   
    peliculas = peliculas.distinct().order_by(
        'titulo'
    ).prefetch_related(
        Prefetch(
            'funciones_sala',
            queryset=funciones,
            to_attr='funciones_filtradas'
        )
    )

    
    estrenos = peliculas.filter(
        es_estreno=True
    )

    en_cartelera = peliculas.filter(
        es_estreno=False
    )

   
    salas = Sala.objects.all().order_by('nombre')

    
    clasificaciones = (
        Pelicula.objects.filter(activa=True)
        .order_by('clasificacion')
        .values_list('clasificacion', flat=True)
        .distinct()
    )

   
    return render(request, 'cartelera/lista.html', {
        'peliculas': peliculas,
        'estrenos': estrenos,
        'en_cartelera': en_cartelera,
        'salas': salas,
        'clasificaciones': clasificaciones,
        'nombre': nombre,
        'clasificacion': clasificacion,
        'sala_seleccionada': sala_seleccionada,
    })
