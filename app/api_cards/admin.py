from django.contrib import admin

from .models import Card


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("card_id", "rut", "fecha_caducidad")
    search_fields = ("card_id", "rut")
    list_filter = ("fecha_caducidad",)
