from datetime import datetime

from django.conf import settings
from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.db import IntegrityError, transaction
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.defaultfilters import slugify
from django.urls import reverse_lazy
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import CreateView, TemplateView

from core.utils import update_api

from .forms import PersonForm, RequestForm, ZoneForm
from .models import Access, Group, GroupHasAccessToZone, LogUpdate, Person, Request, TokenID, Zone


# Decorador personalizado para verificar si el usuario es admin
def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)

admin_required = user_passes_test(is_admin, login_url='/accesos/home')


class IndexView(TemplateView):
    template_name = "accesos/index.html"


class ZoneCreateView(CreateView):
    model = Zone
    form_class = ZoneForm
    # template_name = "accesos/zone_form.html"
    success_url = reverse_lazy("accesos:index")


@login_required
def index(request):
    # Verificar si el usuario es admin
    is_user_admin = request.user.is_staff or request.user.is_superuser
    
    # Si no es admin, redirigir a la vista de solicitud
    if not is_user_admin:
        return render(request, "accesos/home.html", {"is_admin": False})
    
    # Si es admin, mostrar el dashboard completo
    if request.method == "POST":
        # Recibir la request al hacer click en el botón de update
        data = request.POST
        print("data: ", data)
        if data.get("update"):
            update_api()
            return HttpResponseRedirect("/accesos/home")
            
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
        
    dicc = {
        "usuario": "Juanito Perez", 
        "tiempo": last_upd,
        "is_admin": is_user_admin
    }

    return render(request, "accesos/home.html", dicc)


@login_required
@admin_required
def admin_person(request, error=""):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_person"):
            Person.objects.get(id=_id).delete()

        return HttpResponseRedirect("/accesos/persons")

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
@admin_required
def edit_person(request, id):
    person = Person.objects.filter(id=id)
    if request.method == "POST":
        data = request.POST
        PersonForm(data)
        try:
            with transaction.atomic():
                if name := data.get("nombre_completo"):
                    person.update(name=name)
                    person.update(slug_name=slugify(name))

                if rut := data.get("rut"):
                    rut = rut.replace(".", "").replace("-", "")
                    person.update(RUT=rut.upper())

                email = data.get("email")
                if email or email == "":
                    person.update(email=email)
                expiration_date = data.get("expiration_date")
                if expiration_date or expiration_date == "":
                    person.update(expiration_date=expiration_date or None)
                for _id in data.getlist("deleted_tokens"):
                    token = TokenID.objects.get(id=_id)
                    token.delete()
                #editar token
                for edited in data.getlist("edited_tokens"):
                    try:
                        token_id, new_code = edited.split("-", 1)
                        # Validar que el nuevo código no esté repetido
                        if TokenID.objects.filter(RFIDCode=new_code).exclude(id=token_id).exists():
                            print(f"Código duplicado: {new_code}, se ignora.")
                            continue
                        token = TokenID.objects.get(id=token_id)
                        token.RFIDCode = new_code
                        token.save()
                    except (ValueError, TokenID.DoesNotExist):
                        continue

                for token in data.getlist("tokens"):
                    token_array = token.split("-")
                    new_token = TokenID(RUT=person[0], RFIDCode=token_array[0], is_token_enabled=token_array[1] == "true")
                    new_token.save(force_insert=True)

                for _id in data.getlist("habilitar"):
                    token = TokenID.objects.filter(id=_id)
                    token.update(is_token_enabled=True)

                for _id in data.getlist("deshabilitar"):
                    token = TokenID.objects.filter(id=_id)
                    token.update(is_token_enabled=False)

                for group_id in data.getlist("groups"):
                    group = Group.objects.get(id=group_id)
                    person[0].groups.add(group)

                for group_id in data.getlist("deleted_groups"):
                    group = Group.objects.get(id=group_id)
                    person[0].groups.remove(group)

                for zone_id in data.getlist("zones"):
                    new_group = Group.objects.get_or_create(
                        name=f"Grupo usuario {person[0].id}", description="Grupo personal", is_personal=True
                    )[0]
                    zone = Zone.objects.get(id=zone_id)
                    GroupHasAccessToZone.objects.get_or_create(zone=zone, group=new_group, is_active=True)
                    person[0].groups.add(new_group)

                for zone_id in data.getlist("deleted_zones"):
                    group = Group.objects.get(name=f"Grupo usuario {person[0].id}")
                    group_zone = GroupHasAccessToZone.objects.get(zone=zone_id, group=group)
                    group_zone.delete()

                return HttpResponseRedirect("/accesos/persons")
        except IntegrityError as e:
            # TODO: manage error
            print(f"{e=}")
            return HttpResponseRedirect("/accesos/persons")

    tokens = TokenID.objects.filter(RUT=person[0])
    groups = groups = Group.objects.filter(is_personal=False)
    zones = Zone.objects.all()

    dicc = {"person": person[0], "tokens": tokens, "groups": groups, "zones": zones}
    return render(request, "accesos/edit_person.html", dicc)


@login_required
@admin_required
def create_person(request):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)
        try:
            with transaction.atomic():
                expiration_date = data.get("expiration_date") or None
                person = Person.objects.create(
                    name=data.get("nombre_completo"),
                    RUT=data.get("rut").replace(".", "").replace("-", "").upper(),
                    email=data.get("email"),
                    is_student=0,
                    expiration_date=expiration_date,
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
                return HttpResponseRedirect("/accesos/persons")
        except IntegrityError as e:
            print(repr(e))

    groups = Group.objects.filter(is_personal=False)
    zones = Zone.objects.all()
    return render(request, "accesos/create_person.html", {"groups": groups, "zones": zones})


@login_required
@admin_required
def admin_group(request):
    pag = int(request.GET.get("page", 1))
    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_group"):
            Group.objects.get(id=_id).delete()

        return HttpResponseRedirect("/accesos/groups")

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


# @login_required
# def edit_group(request, id):
#     group = Group.objects.filter(id=id)[0]
#     if request.method == "POST":
#         data = request.POST
#         print("data: ", data)
#         try:
#             with transaction.atomic():
#                 if name := data.get("group_name"):
#                     group.nombre = name
#                     group.slug_name = slugify(name)

#                 group.descripcion = data.get("description")

#                 if date := data.get("expiration_date"):
#                     group.expiration_date = date
#                 else:
#                     group.expiration_date = None

#                 group.save()

#                 if added_persons := data.get("persons"):
#                     for _id in added_persons.split(","):
#                         person = Person.objects.get(id=_id)
#                         group.person_set.add(person)

#                 if deleted_persons := data.get("deleted_persons"):
#                     for _id in deleted_persons.split(","):
#                         person = Person.objects.get(id=_id)
#                         group.person_set.remove(person)

#                 for _id in data.getlist("zones"):
#                     zone = Zone.objects.get(id=_id)
#                     GroupHasAccessToZone.objects.get_or_create(zone=zone, group=group, is_active=True)

#                 for _id in data.getlist("deleted_zones"):
#                     group_zone = GroupHasAccessToZone.objects.get(zone=_id, group=group)
#                     group_zone.delete()

#                 return HttpResponseRedirect("/accesos/groups")
#         except IntegrityError as e:
#             print(repr(e))

#     persons = Person.objects.order_by("name").all()
#     zones = Zone.objects.all()
#     formattedDate = group.expiration_date.strftime("%Y-%m-%d") if group.expiration_date else ""
#     return render(request, "accesos/edit_group.html", {"group": group, "persons": persons, "zones": zones, "expiration_date": formattedDate})


@login_required
@admin_required
def edit_group(request, id):
    group = get_object_or_404(Group, id=id)

    if request.method == "POST":
        data = request.POST
        try:
            with transaction.atomic():
                if name := data.get("group_name"):
                    group.name = name
                    group.slug_name = slugify(name)
                group.description = data.get("description", "")
                group.expiration_date = data.get("expiration_date") or None
                group.save()

                # Personas añadidas
                for pid in data.getlist("persons"):
                    person = Person.objects.get(id=pid)
                    group.person_set.add(person)
                # Personas eliminadas
                for pid in data.getlist("deleted_persons"):
                    person = Person.objects.get(id=pid)
                    group.person_set.remove(person)

                # Zonas añadidas
                for zid in data.getlist("zones"):
                    zone = Zone.objects.get(id=zid)
                    GroupHasAccessToZone.objects.get_or_create(zone=zone, group=group, defaults={"is_active": True})
                # Zonas eliminadas
                for zid in data.getlist("deleted_zones"):
                    gz = GroupHasAccessToZone.objects.get(zone=zid, group=group)
                    gz.delete()

            return redirect("accesos:admin_group")

        except IntegrityError as e:
            pass
            # messages.error(request, f"Ocurrió un error al guardar: {e}")

    # GET: carga datos para el formulario
    persons = Person.objects.order_by("name")
    zones = Zone.objects.all()
    formattedDate = group.expiration_date.strftime("%Y-%m-%d") if group.expiration_date else ""

    return render(
        request,
        "accesos/edit_group.html",
        {
            "group": group,
            "persons": persons,
            "zones": zones,
            "expiration_date": formattedDate,
        },
    )


@login_required
@admin_required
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

            return HttpResponseRedirect("/accesos/groups")
        except IntegrityError as e:
            print(repr(e))

    persons = Person.objects.order_by("name").all()
    zones = Zone.objects.all()

    return render(request, "accesos/create_group.html", {"persons": persons, "zones": zones})


@login_required
@admin_required
def admin_zone(request):
    pag = int(request.GET.get("page", 1))

    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_zone"):
            Zone.objects.get(id=_id).delete()

        return HttpResponseRedirect("/accesos/zones")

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
@admin_required
def edit_zone(request, id):
    zone = Zone.objects.filter(id=id)
    if request.method == "POST":
        data = request.POST
        print(data)
        try:
            with transaction.atomic():
                if name := data.get("zone_name"):
                    zone.update(name=name)
                    zone.update(slug_name=slugify(name))

                zone.update(description=data.get("description"))

                for _id in data.getlist("accesses"):
                    access = Access.objects.get(id=_id)
                    zone[0].access_set.add(access)

                for _id in data.getlist("deleted_accesses"):
                    access = Access.objects.get(id=_id)
                    zone[0].access_set.remove(access)

                return HttpResponseRedirect("/accesos/zones")
        except IntegrityError as e:
            print(repr(e))

    accesses = Access.objects.all()
    dicc = {"zone": zone[0], "accesses": accesses}
    return render(request, "accesos/edit_zone.html", dicc)


@login_required
@admin_required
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

            return HttpResponseRedirect("/accesos/zones")
        except IntegrityError as e:
            print(repr(e))

    accesses = Access.objects.all()
    return render(request, "accesos/create_zone.html", {"accesses": accesses})


@login_required
@admin_required
def admin_access(request):
    pag = int(request.GET.get("page", 1))

    if request.method == "POST":
        data = request.POST
        print("data: ", data)

        for _id in data.getlist("check_access"):
            Access.objects.get(id=_id).delete()

        return HttpResponseRedirect("/accesos/access")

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
@admin_required
def edit_access(request, id):
    access = Access.objects.filter(id=id)
    if request.method == "POST":
        data = request.POST
        try:
            with transaction.atomic():
                if data.get("nombre"):
                    access.update(name=data.get("nombre"))
                    access.update(slug_name=slugify(data.get("nombre")))

                access.update(description=data.get("descripcion"))

                if data.get("access_code"):
                    access.update(access_code=data.get("access_code"))

                return HttpResponseRedirect("/accesos/access")
        except IntegrityError as e:
            print(repr(e))

    dicc = {"access": access[0]}
    return render(request, "accesos/edit_access.html", dicc)


@login_required
@admin_required
def create_access(request):
    if request.method == "POST":
        data = request.POST
        print("data: ", data)
        try:
            with transaction.atomic():
                Access.objects.create(name=data.get("nombre"), description=data.get("descripcion"), access_code=data.get("access_code"))
            return HttpResponseRedirect("/accesos/access")
        except IntegrityError as e:
            print(repr(e))
    return render(request, "accesos/create_access.html")


@login_required
def create_request(request):
    if request.method == "POST":
        form = RequestForm(request.POST)
        if form.is_valid():
            Request.objects.create(
                person_name=form.cleaned_data["person_name"],
                person_rut=form.cleaned_data["rut"],
                person_email=form.cleaned_data["email"],
                rfid_code=form.cleaned_data["rfid_code"],
                visit_reason=form.cleaned_data["visit_reason"],
                status="pendiente",
            )
            return redirect("accesos:list_requests")
    else:
        form = RequestForm()
    return render(request, "accesos/create_request.html", {"form": form})


@login_required
@admin_required
def list_requests(request):
    requests = Request.objects.all().order_by("-created_at")
    return render(request, "accesos/list_requests.html", {"requests": requests})


@login_required
@admin_required
def accept_request(request, request_id):
    req = get_object_or_404(Request, id=request_id)

    # Crear persona
    person = Person.objects.create(
        name=req.person_name, RUT=req.person_rut.replace(".", "").replace("-", "").upper(), email=req.person_email, is_student=False
    )

    # Crear token
    TokenID.objects.create(RUT=person, RFIDCode=req.rfid_code, is_token_enabled=True)

    # Actualizar estado
    req.status = "aceptada"
    req.save()

    return redirect("accesos:list_requests")


@login_required
@admin_required
def reject_request(request, request_id):
    req = get_object_or_404(Request, id=request_id)
    req.delete()
    return redirect("accesos:list_requests")


@csrf_exempt
def check_access(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    rfid_code = request.POST.get("card_id")
    zone_id = request.POST.get("zone_id")

    if not rfid_code or not zone_id:
        return JsonResponse({"error": "Missing card_id or zone_id"}, status=400)

    try:
        token = TokenID.objects.select_related("RUT").get(RFIDCode=rfid_code, is_token_enabled=True)
    except TokenID.DoesNotExist:
        return JsonResponse({"access": False, "reason": "Invalid or disabled token"}, status=404)

    try:
        zone = Zone.objects.get(id=zone_id)
    except Zone.DoesNotExist:
        return JsonResponse({"access": False, "reason": "Zone not found"}, status=404)

    # Recorremos los grupos del usuario
    for group in token.RUT.groups.all():
        if group.is_expired:
            continue

        has_access = GroupHasAccessToZone.objects.filter(group=group, zone=zone, is_active=True).exists()

        if has_access:
            return JsonResponse({"access": True})

    return JsonResponse({"access": False, "reason": "No active group with access to zone"})