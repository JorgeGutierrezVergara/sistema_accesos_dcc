# access_is2/admin.py

from django.contrib import admin

from .models import (
    Access,
    Group,
    GroupHasAccessToZone,
    LogUpdate,
    Parametro,
    Person,
    PersonBelongsToGroup,
    Programa,
    Student,
    TokenID,
    Zone,
    Request,
)


class GroupHasAccessToZoneInline(admin.TabularInline):
    model = GroupHasAccessToZone
    extra = 1


class PersonBelongsToGroupInline(admin.TabularInline):
    model = PersonBelongsToGroup
    extra = 1


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "slug_name")
    search_fields = ("name",)
    prepopulated_fields = {"slug_name": ("name",)}


@admin.register(Access)
class AccessAdmin(admin.ModelAdmin):
    list_display = ("name", "access_code", "zone", "slug_name")
    search_fields = ("name", "access_code")
    list_filter = ("zone",)
    prepopulated_fields = {"slug_name": ("name",)}


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "expiration_date", "is_personal", "is_expired", "slug_name")
    search_fields = ("name",)
    inlines = [GroupHasAccessToZoneInline]
    prepopulated_fields = {"slug_name": ("name",)}


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ("name", "RUT", "email", "is_student", "is_local", "slug_name")
    search_fields = ("name", "RUT", "email")
    list_filter = ("is_local", "is_student")
    inlines = [PersonBelongsToGroupInline]
    prepopulated_fields = {"slug_name": ("name",)}


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "RUT",
        "is_regular",
        "is_DCC",
    )
    search_fields = (
        "name",
        "RUT",
    )
    list_filter = ("is_regular", "is_DCC")


@admin.register(TokenID)
class TokenIDAdmin(admin.ModelAdmin):
    list_display = ("RUT", "RFIDCode", "is_token_enabled")
    search_fields = ("RFIDCode", "RUT__name")


@admin.register(LogUpdate)
class LogUpdateAdmin(admin.ModelAdmin):
    list_display = ("day", "hour")


# Las relaciones intermedias también se pueden registrar si quieres verlas directamente:
@admin.register(PersonBelongsToGroup)
class PersonBelongsToGroupAdmin(admin.ModelAdmin):
    list_display = ("person", "group")


@admin.register(GroupHasAccessToZone)
class GroupHasAccessToZoneAdmin(admin.ModelAdmin):
    list_display = ("group", "zone", "is_active")


@admin.register(Parametro)
class ParametroAdmin(admin.ModelAdmin):
    list_display = (
        "identificador",
        "nombre",
        "valor",
    )
    search_fields = (
        "identificador",
        "nombre",
    )
    list_filter = (("identificador"),)


@admin.register(Programa)
class ProgramaAdmin(admin.ModelAdmin):
    list_display = (
        "nombre",
        "mufasa_id",
    )
    search_fields = ("nombre",)

# @admin.register(Request)
# class RequestAdmin(admin.ModelAdmin):
#      list_display = ("person_name", "person_rut", "person_email", "rfid_code", "visit_reason", "status", "created_at")
#      search_fields = ("person__name", "token__RFIDCode", "visit_reason")
#      list_filter = ("status", "created_at")

@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = (
        "person_name",
        "person_rut",
        "rfid_code",
        "status",
        "created_at",
    )
    search_fields = (
        "person_name",
        "person_rut",
        "rfid_code",
        "visit_reason",
    )
    list_filter = (
        "status",
        "created_at",
    )
    readonly_fields = ("created_at",)