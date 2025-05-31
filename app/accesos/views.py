from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from datetime import datetime

from django.shortcuts import render
from django.conf import settings
from django.db import IntegrityError, transaction
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.template.defaultfilters import slugify

from .forms import ZoneForm
from .models import Access, Group, GroupHasAccessToZone, LogUpdate, Person, TokenID, Zone

class IndexView(TemplateView):
    template_name = "accesos/index.html"


class ZoneCreateView(CreateView):
    model = Zone
    form_class = ZoneForm
    # template_name = "accesos/zone_form.html"
    success_url = reverse_lazy("accesos:index")


@login_required
def index(request):
    if request.method == "POST":
        # Recibir la request al hacer click en el botón de update
        data = request.POST
        print("data: ", data)
        if data.update:
            # update_api()
            return HttpResponseRedirect("/")
    format = "%d/%m/%Y %H:%M:%S"
    now = datetime.now().strftime(format)
    last_log = LogUpdate.objects.all().last()

    if last_log:
        last_log_date = last_log.day + " " + last_log.hour
        delta_date = datetime.strptime(now, format) - datetime.strptime(last_log_date, format)
        if delta_date.days > 3:
            last_upd = str(delta_date.days) + " días."

        else:
            last_upd = str(delta_date.days * 24 + int(delta_date.seconds / (60 * 60))) + " hora(s)."

    else:
        last_upd = -1
    dicc = {"usuario": "Juanito Perez", "tiempo": last_upd}

    return render(request, "accesos/home.html", dicc)


@login_required
def admin_person(request, error=""):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_person"):
            Person.objects.get(id=_id).delete()

        return HttpResponseRedirect("/persons")

    if request.method == "GET":
        data = request.GET
        search = request.GET.get("search", "")

        if search:
            persons_name = Person.objects.filter(slug_name__icontains=slugify(search))
            persons_rut = Person.objects.filter(RUT__iexact=search.replace(".", "").replace("-", ""))
            persons = persons_name | persons_rut

            try:
                token = TokenID.objects.get(RFIDCode=search)
                token_person = token.RUT
                persons = persons | Person.objects.filter(RUT=token_person.RUT)
            except TokenID.DoesNotExist:
                pass

        else:
            persons = Person.objects.all()

        pag = int(request.GET.get("page", 1))

        person_count = persons.count()

        # calculamos el total de paginas posible con los datos
        total_pages = max(
            1,
            (person_count // settings.AMOUNT_ROWS) + 1 if person_count % settings.AMOUNT_ROWS > 0 else person_count // settings.AMOUNT_ROWS,
        )

        print("total pages: ", total_pages)
        # verifico que la pagina este en el rango y sino, redifino la variable
        if pag < 1:  # si la pagina solicitada es menor que 0, pag es igual a 1
            pag = 1
        elif pag > total_pages:  # si la pagina solicitada es mayor al total de paginas,pag es igual a la ultima pagina
            pag = total_pages

        # selecciona los registros que iran en la tabla
        print("pag: ", pag)
        test_data = persons[settings.AMOUNT_ROWS * (pag - 1) : settings.AMOUNT_ROWS * pag]

        paginamiento = {"actual": pag, "total_pages": total_pages}
        dicc = {"test_data": test_data, "paginamiento": paginamiento, "error": error, "search": search}
        return render(request, "accesos/admin_person.html", dicc)


@login_required
def create_person(request):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)
        try:
            with transaction.atomic():
                person = Person.objects.create(
                    name=data.get("nombre_completo"),
                    RUT=data.get("rut").replace(".", "").replace("-", "").upper(),
                    email=data.get("email"),
                    is_student=0,
                )
                for token in data.getlist("tokens"):
                    token_array = token.split("-")
                    new_token = TokenID(RUT=person, RFIDCode=token_array[0], is_token_enabled=token_array[1] == "true")
                    new_token.save(force_insert=True)
                for group_id in data.getlist("groups"):
                    group = Group.objects.get(id=group_id)
                    person.groups.add(group)

                for zone_id in data.getlist("zones"):
                    new_group = Group.objects.get_or_create(
                        name=f"Grupo usuario {person.id}",
                        description="Grupo personal",
                        is_personal=True,
                    )[0]
                    zone = Zone.objects.get(id=zone_id)
                    GroupHasAccessToZone.objects.get_or_create(zone=zone, group=new_group, is_active=True)
                    person.groups.add(new_group)
                return HttpResponseRedirect("/persons")
        except IntegrityError as e:
            print(repr(e))

    groups = Group.objects.filter(is_personal=False)
    zones = Zone.objects.all()
    return render(request, "accesos/create_person.html", {"groups": groups, "zones": zones})


@login_required
def admin_group(request):
    pag = int(request.GET.get("page", 1))
    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_group"):
            Group.objects.get(id=_id).delete()

        return HttpResponseRedirect("/groups")

    if request.method == "GET":
        data = request.GET
        search = request.GET.get("search", "")
        if search:
            groups = Group.objects.filter(is_personal=False, slug_name__icontains=slugify(search))
        else:
            groups = Group.objects.filter(is_personal=False)

        group_count = groups.count()
        total_pages = max(
            1, (group_count // settings.AMOUNT_ROWS) + 1 if group_count % settings.AMOUNT_ROWS > 0 else group_count // settings.AMOUNT_ROWS
        )

        # verifico que la pagina este en el rango y sino, redifino la variable
        if pag < 1:  # si la pagina solicitada es menor que 0, pag es igual a 1
            pag = 1
        elif pag > total_pages:  # si la pagina solicitada es mayor al total de paginas,pag es igual a la ultima pagina
            pag = total_pages

        # selecciona los registros que iran en la tabla
        groups_data = groups[settings.AMOUNT_ROWS * (pag - 1) : settings.AMOUNT_ROWS * pag]

        paginamiento = {"actual": pag, "total_pages": total_pages}
        dicc = {"groups": groups_data, "paginamiento": paginamiento, "search": search}
        return render(request, "accesos/admin_group.html", dicc)


@login_required
def create_group(request):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)
        try:
            with transaction.atomic():
                group = Group.objects.create(
                    name=data.get("nombre_grupo"),
                    description=data.get("descripcion"),
                    expiration_date=data.get("expiration_date") if data.get("expiration_date") else None,
                )

                for zone_id in data.getlist("zones"):
                    zone = Zone.objects.get(id=zone_id)
                    GroupHasAccessToZone.objects.create(zone=zone, group=group, is_active=True)
                    group.zones.add(zone)

                for person_id in data.getlist("persons"):
                    person = Person.objects.get(id=person_id)
                    person.groups.add(group)

            return HttpResponseRedirect("/groups")
        except IntegrityError as e:
            print(repr(e))

    persons = Person.objects.order_by("name").all()
    zones = Zone.objects.all()

    return render(request, "accesos/create_group.html", {"persons": persons, "zones": zones})

@login_required
def admin_zone(request):
    pag = int(request.GET.get("page", 1))

    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_zone"):
            Zone.objects.get(id=_id).delete()

        return HttpResponseRedirect("/zones")

    if request.method == "GET":
        data = request.GET
        search = request.GET.get("search", "")
        if search:
            zones = Zone.objects.filter(slug_name__icontains=slugify(search))
        else:
            zones = Zone.objects.all()
        zone_count = zones.count()
        total_pages = max(
            1, (zone_count // settings.AMOUNT_ROWS) + 1 if zone_count % settings.AMOUNT_ROWS > 0 else zone_count // settings.AMOUNT_ROWS
        )

        # verifico que la pagina este en el rango y sino, redifino la variable
        if pag < 1:  # si la pagina solicitada es menor que 0, pag es igual a 1
            pag = 1
        elif pag > total_pages:  # si la pagina solicitada es mayor al total de paginas,pag es igual a la ultima pagina
            pag = total_pages

        # selecciona los registros que iran en la tabla
        zone_data = zones[settings.AMOUNT_ROWS * (pag - 1) : settings.AMOUNT_ROWS * pag]

        paginamiento = {"actual": pag, "total_pages": total_pages}
        dicc = {"zones": zone_data, "paginamiento": paginamiento, "search": search}
        return render(request, "accesos/admin_zone.html", dicc)


@login_required
def create_zone(request):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)
        try:
            with transaction.atomic():
                zone = Zone.objects.create(name=data.get("nombre_zona"), description=data.get("descripcion"))

                for access_id in data.getlist("accesses"):
                    access = Access.objects.get(id=access_id)
                    access.zone = zone
                    access.save()

            return HttpResponseRedirect("/zones")
        except IntegrityError as e:
            print(repr(e))

    accesses = Access.objects.all()
    return render(request, "accesos/create_zone.html", {"accesses": accesses})


@login_required
def admin_access(request):
    pag = int(request.GET.get("page", 1))

    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_access"):
            Access.objects.get(id=_id).delete()

        return HttpResponseRedirect("/access")

    if request.method == "GET":
        data = request.GET
        search = request.GET.get("search", "")
        if search:
            access_name = Access.objects.filter(slug_name__icontains=slugify(search))

            if search.lower() == "no designada":
                access_zone = Access.objects.filter(zone__isnull=True)
            else:
                zones_name = Zone.objects.filter(slug_name__icontains=slugify(search)).values_list("id", flat=True)
                access_zone = Access.objects.filter(zone__in=zones_name)

            accesses = access_name | access_zone

        else:
            accesses = Access.objects.all()

        access_count = accesses.count()
        total_pages = max(
            1,
            (access_count // settings.AMOUNT_ROWS) + 1 if access_count % settings.AMOUNT_ROWS > 0 else access_count // settings.AMOUNT_ROWS,
        )

        # verifico que la pagina este en el rango y sino, redifino la variable
        if pag < 1:  # si la pagina solicitada es menor que 0, pag es igual a 1
            pag = 1
        elif pag > total_pages:  # si la pagina solicitada es mayor al total de paginas,pag es igual a la ultima pagina
            pag = total_pages

        # selecciona los registros que iran en la tabla
        access_data = accesses[settings.AMOUNT_ROWS * (pag - 1) : settings.AMOUNT_ROWS * pag]

        paginamiento = {"actual": pag, "total_pages": total_pages}
        dicc = {"accesses": access_data, "paginamiento": paginamiento, "search": search}
        return render(request, "accesos/admin_access.html", dicc)


@login_required
def create_access(request):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)
        try:
            with transaction.atomic():
                Access.objects.create(name=data.get("nombre"), description=data.get("descripcion"), access_code=data.get("access_code"))
            return HttpResponseRedirect("/access")
        except IntegrityError as e:
            print(repr(e))
    return render(request, "accesos/create_access.html")
