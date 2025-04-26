from django.contrib.auth.models import Group
from users.models import CustomUser as User

from django.db import models


class Zona(models.Model):
    id = models.CharField(max_length=50, primary_key=True)
    nombre = models.CharField(max_length=50)
    grupos = models.ManyToManyField(Group, related_name="grupos")

    def get_grupos_lst(self):
        return " ".join([grupo.name for grupo in self.grupos.all()])

    def __str__(self):
        return self.nombre


class Token(models.Model):
    class Tipo(models.IntegerChoices):
        TUI = 1, "TUI"
        TDCC = 2, "Token DCC"
        OTRO = 3, "Otro"

    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    tipo = models.IntegerField(choices=Tipo.choices, default=Tipo.TDCC)
    numero = models.CharField(max_length=100, unique=True)
    fecha_creacion = models.DateField(auto_now_add=True)
    fecha_modificacion = models.DateField(auto_now=True)
    fecha_expiracion = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.numero} - {self.tipo} - {self.usuario}"
