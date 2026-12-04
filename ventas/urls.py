
from django.urls import path
from . import views

urlpatterns = [
    path(
        'comprar/<int:funcion_id>/',
        views.comprar_boleto,
        name='comprar_boleto'
    ),
    path(
        'mis-boletos/',
        views.mis_boletos,
        name='mis_boletos'
    ),
    path(
        'ticket/<int:compra_id>/',
        views.ver_ticket,
        name='ver_ticket'
    ),
    path(
        'codigo-barras/<int:compra_id>/',
        views.codigo_barras,
        name='codigo_barras'
    ),
    path(
        'cancelar-compra/<int:compra_id>/',
        views.cancelar_compra,
        name='cancelar_compra'
    ),
]
