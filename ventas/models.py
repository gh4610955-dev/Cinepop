
import uuid

from django.db import models
from django.conf import settings


class Compra(models.Model):

    ESTADO_CHOICES = [
        ('activa', 'Activa'),
        ('cancelada', 'Cancelada'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    funcion = models.ForeignKey(
        'salas.Funcion',
        on_delete=models.CASCADE
    )

    cantidad = models.PositiveIntegerField(
        default=1
    )

    fecha_compra = models.DateTimeField(
        auto_now_add=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='activa'
    )

    codigo = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    def __str__(self):
        if self.usuario:
            cliente = self.usuario.username
        else:
            cliente = 'Invitado'

        return f"{cliente} - {self.funcion} - {self.estado}"
