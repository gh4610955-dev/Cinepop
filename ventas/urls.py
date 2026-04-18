from django.urls import path
from . import views

urlpatterns = [
    path('comprar/<int:funcion_id>/', views.comprar_boleto, name='comprar_boleto'),
    path('mis-boletos/', views.mis_boletos, name='mis_boletos'),
    path('cancelar-compra/<int:compra_id>/', views.cancelar_compra, name='cancelar_compra'),
    path('ticket/<int:compra_id>/', views.ver_ticket, name='ver_ticket'),
]