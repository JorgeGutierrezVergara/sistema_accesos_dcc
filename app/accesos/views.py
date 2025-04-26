import random

from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.utils.functional import SimpleLazyObject
from django.views import View


class AccessDummy:
    def __init__(self, id, nombre, descripcion, zone=None):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.zone = zone


class ZoneDummy:
    def __init__(self, id, nombre, descripcion=None):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion


class GroupDummy:
    def __init__(self, id, nombre, descripcion, is_expired=False):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.is_expired = is_expired


class PersonDummy:
    def __init__(self, id, nombre, RUT, is_local=True):
        self.id = id
        self.nombre = nombre
        self.RUT = RUT
        self.is_local = is_local


class AdminAccessView(View):
    template_name = "accesos/admin_access.html"

    def get(self, request):
        zone1 = ZoneDummy(1, "Zona Norte")
        zone2 = ZoneDummy(2, "Zona Sur")
        accesses = [
            AccessDummy(1, "Acceso Principal", "Entrada principal", zone1),
            AccessDummy(2, "Acceso Secundario", "Entrada lateral", zone2),
            AccessDummy(3, "Acceso Servicio", "Entrada proveedores", None),
        ]
        return render(request, self.template_name, {"accesses": accesses, "search": request.GET.get("search", "")})


class AdminGroupView(View):
    template_name = "accesos/admin_group.html"

    def get(self, request):
        groups = [
            GroupDummy(1, "Grupo A", "Acceso general"),
            GroupDummy(2, "Grupo B", "Acceso especial", True),
            GroupDummy(3, "Grupo C", "Acceso visitantes"),
        ]
        return render(request, self.template_name, {"groups": groups, "search": request.GET.get("search", "")})


class AdminPersonView(View):
    template_name = "accesos/admin_person.html"

    def get(self, request):
        test_data = [
            PersonDummy(1, "Juan Pérez", "12345678K"),
            PersonDummy(2, "María Gómez", "98765432-1", False),
            PersonDummy(3, "Pedro Martínez", "11222333-4"),
        ]
        return render(
            request,
            self.template_name,
            {"test_data": test_data, "search": request.GET.get("search", ""), "error": request.GET.get("error", "")},
        )


class AdminZoneView(View):
    template_name = "accesos/admin_zone.html"

    def get(self, request):
        zones = [
            ZoneDummy(1, "Zona Norte", "Área norte"),
            ZoneDummy(2, "Zona Sur", "Área sur"),
            ZoneDummy(3, "Zona Central", "Área central"),
        ]
        return render(request, self.template_name, {"zones": zones, "search": request.GET.get("search", "")})


class CreateAccessView(View):
    template_name = "accesos/create_access.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        return HttpResponseRedirect(reverse("accesos:admin_access"))


class HomeView(View):
    template_name = "accesos/home.html"

    def get(self, request):
        minutos = random.randint(-1, 120)
        if minutos == -1:
            tiempo = minutos
        elif minutos < 60:
            tiempo = "0 hora(s)."
        else:
            tiempo = f"{minutos // 60} hora(s)."
        return render(request, self.template_name, {"tiempo": tiempo})

    def post(self, request):
        return HttpResponseRedirect(reverse("accesos:home"))


class EditAccessView(View):
    template_name = "accesos/edit_access.html"

    def get(self, request, id):
        access = {"id": id, "nombre": f"Acceso {id}", "access_code": f"COD{id:04d}", "descripcion": f"Desc acceso {id}"}
        return render(request, self.template_name, {"access": access})

    def post(self, request, id):
        return HttpResponseRedirect(reverse("accesos:admin_access"))


class DummyPersonSimple:
    def __init__(self, id, nombre):
        self.id = id
        self.nombre = nombre


class DummyZoneSimple:
    def __init__(self, id, nombre):
        self.id = id
        self.nombre = nombre


class DummyGroupFull:
    def __init__(self, id, nombre, descripcion, is_expired, person_set, zones):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.is_expired = is_expired
        self.person_set = person_set
        self.zones = zones

    def person_set_all(self):
        return self.person_set

    def zones_all(self):
        return self.zones


class EditGroupView(View):
    template_name = "accesos/edit_group.html"

    def get(self, request, id):
        persons_in_group = [DummyPersonSimple(1, "Juan Pérez"), DummyPersonSimple(2, "Ana Gómez")]
        zones_in_group = [DummyZoneSimple(1, "Zona Norte"), DummyZoneSimple(2, "Zona Centro")]
        group = DummyGroupFull(id, f"Grupo {id}", f"Desc grupo {id}", False, persons_in_group, zones_in_group)
        persons = [DummyPersonSimple(3, "Luis Fernández"), DummyPersonSimple(4, "Carla Rojas")]
        zones = [DummyZoneSimple(3, "Zona Sur"), DummyZoneSimple(4, "Zona Este")]
        return render(
            request,
            self.template_name,
            {"group": SimpleLazyObject(lambda: group), "persons": persons, "zones": zones, "expiration_date": ""},
        )

    def post(self, request, id):
        return HttpResponseRedirect(reverse("accesos:admin_group"))


class DummyToken:
    def __init__(self, id, RFIDCode, is_token_enabled=True):
        self.id = id
        self.RFIDCode = RFIDCode
        self.is_token_enabled = is_token_enabled


class DummyGroupForPerson:
    def __init__(self, id, nombre, is_expired=False, is_personal=False, zones=None):
        self.id = id
        self.nombre = nombre
        self.is_expired = is_expired
        self.is_personal = is_personal
        self.zones = zones or []


class DummyZoneForPerson:
    def __init__(self, id, nombre):
        self.id = id
        self.nombre = nombre


class DummyPersonFull:
    def __init__(self, id, nombre, RUT, email, is_local=True, groups=None):
        self.id = id
        self.nombre = nombre
        self.RUT = RUT
        self.email = email
        self.is_local = is_local
        self.groups = groups or []

    def groups_all(self):
        return self.groups


class EditPersonView(View):
    template_name = "accesos/edit_person.html"

    def get(self, request, id):
        zones1 = [DummyZoneForPerson(1, "Zona Norte"), DummyZoneForPerson(2, "Zona Sur")]
        zones2 = [DummyZoneForPerson(3, "Zona Centro")]
        groups = [
            DummyGroupForPerson(1, "Grupo General", is_personal=False, zones=zones1),
            DummyGroupForPerson(2, "Grupo Especial", is_personal=True, zones=zones2),
        ]
        person = DummyPersonFull(id, f"Persona {id}", "12.345.678-9", "persona@example.com", True, groups)
        tokens = [
            DummyToken(1, "1234567890"),
            DummyToken(2, "9876543210", False),
        ]
        all_groups = [
            DummyGroupForPerson(3, "Grupo Nuevo"),
            DummyGroupForPerson(4, "Grupo Invitados"),
        ]
        all_zones = [
            DummyZoneForPerson(4, "Zona Este"),
            DummyZoneForPerson(5, "Zona Oeste"),
        ]
        return render(request, self.template_name, {"person": person, "tokens": tokens, "groups": all_groups, "zones": all_zones})

    def post(self, request, id):
        return HttpResponseRedirect(reverse("accesos:admin_person"))
