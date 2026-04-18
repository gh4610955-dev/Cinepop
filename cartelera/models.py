from django.db import models

class Pelicula(models.Model):
    titulo = models.CharField(max_length=100)
    descripcion = models.TextField()
    duracion = models.IntegerField()
    clasificacion = models.CharField(max_length=10)
    activa = models.BooleanField(default=True)

    imagen = models.ImageField(upload_to='peliculas/', null=True, blank=True)

    def __str__(self):
        return self.titulo


