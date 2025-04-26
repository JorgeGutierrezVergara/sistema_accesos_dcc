# from django.contrib import admin

# from .models import Token, Zona


# @admin.register(Zona)
# class ZonaAdmin(admin.ModelAdmin):
#     list_display = ("id", "nombre", "get_grupos_lst")
#     filter_horizontal = ("grupos",)

#     def get_grupos_lst(self, obj):
#         return obj.get_grupos_lst()

#     get_grupos_lst.short_description = "Grupos"


# @admin.register(Token)
# class TokenAdmin(admin.ModelAdmin):
#     list_display = ("numero", "usuario", "fecha_creacion", "fecha_modificacion", "fecha_expiracion")
#     readonly_fields = ("fecha_creacion", "fecha_modificacion")
#     search_fields = ("usuario__username", "numero")
#     list_filter = ("tipo",)
