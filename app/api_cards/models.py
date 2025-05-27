from django.db import models

# Create your models here.


class Card(models.Model):
    card_id = models.CharField(max_length=32, unique=True)
    rut = models.CharField(max_length=16)
    fecha_caducidad = models.DateField()

    def __str__(self):
        return f"{self.card_id} - {self.rut} - {self.fecha_caducidad}"
