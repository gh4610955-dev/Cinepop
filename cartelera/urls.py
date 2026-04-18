from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.lista_peliculas, name='lista_peliculas'),
    path('ventas/', include('ventas.urls')),
]