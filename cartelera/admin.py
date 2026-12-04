
from django.contrib import admin
from .models import Pelicula


@admin.register(Pelicula)
class PeliculaAdmin(admin.ModelAdmin):

    list_display = (
        'titulo',
        'clasificacion',
        'es_estreno',
        'activa'
    )

    list_filter = (
        'es_estreno',
        'clasificacion',
        'activa'
    )

    search_fields = ('titulo',)

    list_editable = ('es_estreno', 'activa')
