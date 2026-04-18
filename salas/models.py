from django.db import models
from cartelera.models import Pelicula


class Sala(models.Model):
    nombre = models.CharField(max_length=50)
    capacidad = models.PositiveIntegerField()

    def __str__(self):
        return self.nombre


class Funcion(models.Model):
    pelicula = models.ForeignKey(
        Pelicula,
        on_delete=models.CASCADE,
        related_name='funciones_sala'
    )
    sala = models.ForeignKey(
        Sala,
        on_delete=models.CASCADE,
        related_name='funciones'
    )
    fecha = models.DateField()
    hora = models.TimeField()
    precio = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return f"{self.pelicula.titulo} - {self.fecha} {self.hora}"