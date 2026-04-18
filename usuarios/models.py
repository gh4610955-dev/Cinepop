from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    ROLES = (
        ('cliente', 'Cliente'),
        ('trabajador', 'Trabajador'),
        ('admin', 'Administrador'),
        ('soporte', 'Soporte'),
    )
    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default='cliente'
    )

    def __str__(self):
        return self.username