from django.shortcuts import render
from .models import Pelicula

def lista_peliculas(request):
    peliculas = Pelicula.objects.filter(activa=True).prefetch_related('funciones_sala')
    return render(request, 'cartelera/lista.html', {'peliculas': peliculas})