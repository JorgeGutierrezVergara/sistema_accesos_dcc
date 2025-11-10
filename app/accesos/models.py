from datetime import date, datetime

from django.db import models
from django.template.defaultfilters import slugify
from tinymce.models import HTMLField

from core.models import BaseModel


class Zone(BaseModel):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    slug_name = models.CharField(max_length=50, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super().save(*args, **kwargs)


class Group(BaseModel):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    expiration_date = models.DateField(null=True)
    is_personal = models.BooleanField(default=False)
    zones = models.ManyToManyField(Zone, through="GroupHasAccessToZone")
    slug_name = models.CharField(max_length=50, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        today = date.today()
        return self.expiration_date and self.expiration_date < today


class Person(BaseModel):
    name = models.CharField(max_length=100)
    RUT = models.CharField(max_length=20, unique=True)
    email = models.CharField(max_length=50)
    is_student = models.PositiveSmallIntegerField()
    is_local = models.BooleanField(default=True)
    groups = models.ManyToManyField(Group, through="PersonBelongsToGroup")
    slug_name = models.CharField(max_length=100, blank=True)
    expiration_date = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        today = date.today()
        return self.expiration_date and self.expiration_date < today


class Student(Person):
    is_regular = models.BooleanField()
    is_DCC = models.BooleanField()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        from accesos.models import (  # Importación local para evitar problemas de dependencias circulares
            Group,
            GroupHasAccessToZone,
            PersonBelongsToGroup,
            Zone,
        )

        try:
            group, _ = Group.objects.get_or_create(
                name="Estudiantes DCC", defaults={"description": "Grupo de estudiantes regulares con codigo DCC o algun curso DCC"}
            )
            PersonBelongsToGroup.objects.get_or_create(person=self, group=group)

            zonas_deseadas = ["Zona edificio Norte", "Tercer piso poniente", "Segundo piso poniente"]
            zonas = Zone.objects.filter(name__in=zonas_deseadas)
            for zona in zonas:
                GroupHasAccessToZone.objects.get_or_create(group=group, zone=zona, defaults={"is_active": True})
        except Exception as e:
            # Puedes loggear el error si lo deseas
            pass


class TokenID(BaseModel):
    RUT = models.ForeignKey(Person, on_delete=models.CASCADE)
    RFIDCode = models.CharField(max_length=50, unique=True)
    is_token_enabled = models.BooleanField()


class PersonBelongsToGroup(BaseModel):
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)


class GroupHasAccessToZone(BaseModel):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    is_active = models.BooleanField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["group", "zone"], name="No duplicated group-zone pairs"),
        ]


class Access(BaseModel):
    name = models.CharField(max_length=50)
    description = models.TextField()
    access_code = models.CharField(max_length=50)
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True)
    slug_name = models.CharField(max_length=50, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super().save(*args, **kwargs)

    def has_access(self, rfid_code):
        """
        Verifica si un token RFID tiene acceso permitido a esta zona.
        """
        try:
            zone_groups = self.zone.group_set
            token = TokenID.objects.get(RFIDCode=rfid_code)
            for group in zone_groups.all():
                if token.RUT.groups.filter(id=group.id).exists() and not group.is_expired:
                    return True
            return False
        except Exception:
            return False


def current_day():
    return datetime.now().strftime("%d/%m/%Y")


def current_hour():
    return datetime.now().strftime("%H:%M:%S")


class LogUpdate(BaseModel):
    day = models.CharField(max_length=50, default=current_day)
    hour = models.CharField(max_length=50, default=current_hour)


class Texto(BaseModel):
    identificador = models.CharField(max_length=250, null=True, verbose_name="Identificador")
    texto = HTMLField()

    def __str__(self):
        return self.identificador


class Parametro(BaseModel):
    nombre = models.CharField(max_length=100, blank=True, null=True, verbose_name="Nombre")
    identificador = models.CharField(max_length=250, null=True, db_index=True, verbose_name="Identificador")
    valor = models.CharField(max_length=250, null=True, verbose_name="Valor")

    class Tipo(models.TextChoices):
        TEXTO = "texto", "Texto"
        NUMERO = "numero", "Número"
        DECIMAL = "decimal", "Decimal"
        FECHA = "fecha", "Fecha"
        FECHA_HORA = "fecha_hora", "Fecha y Hora"
        BOOLEANO = "booleano", "Booleano"
        TIPO_INT = "tipo_int", "Tipo Entero"

    tipo = models.CharField(max_length=50, choices=Tipo.choices, default=Tipo.TEXTO, verbose_name="Tipo")

    @property
    def get_valor(self):
        """
        Devuelve el valor del parámetro convertido al tipo correspondiente.
        """
        if self.tipo == self.Tipo.NUMERO:
            return int(self.valor)
        if self.tipo == self.Tipo.DECIMAL:
            return float(self.valor)
        if self.tipo == self.Tipo.FECHA:
            return date.strptime(self.valor, "%Y-%m-%d %H:%M:%S")
        if self.tipo == self.Tipo.FECHA_HORA:
            return datetime.strptime(self.valor, "%Y-%m-%d %H:%M:%S")
        if self.tipo == self.Tipo.BOOLEANO:
            return self.valor.lower() in ("true", "1")
        return self.valor

    def __str__(self):
        return f"{self.identificador}: {self.valor}"


class Programa(BaseModel):
    nombre = models.CharField(max_length=254, default="", verbose_name="Nombre del programa")
    mufasa_id = models.CharField(max_length=254, blank=True, null=True, unique=True, verbose_name="Identificador externo")


class Request(models.Model):
    person_name = models.CharField(max_length=100)
    person_rut = models.CharField(max_length=12)
    person_email = models.EmailField(blank=True)
    rfid_code = models.CharField(max_length=50)
    visit_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="pendiente")


### NUEVO ###

class AccessLog(BaseModel):
    """Registro de intentos de acceso al DCC"""
    
    class AccessResult(models.TextChoices):
        GRANTED = 'granted', 'Acceso Concedido'
        DENIED_TOKEN = 'denied_token', 'Token Inválido'
        DENIED_ZONE = 'denied_zone', 'Zona No Encontrada'
        DENIED_PERMISSION = 'denied_permission', 'Sin Permisos'
        DENIED_EXPIRED = 'denied_expired', 'Grupo Expirado'
        ERROR = 'error', 'Error del Sistema'
    
    rfid_code = models.CharField(max_length=50, db_index=True, verbose_name="Código RFID")
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Zona")
    person = models.ForeignKey(Person, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Persona")
    result = models.CharField(max_length=20, choices=AccessResult.choices, verbose_name="Resultado")
    reason = models.TextField(blank=True, verbose_name="Motivo")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP de Origen")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Fecha y Hora")
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Log de Acceso"
        verbose_name_plural = "Logs de Acceso"
        indexes = [
            models.Index(fields=['-timestamp', 'result']),
            models.Index(fields=['person', '-timestamp']),
        ]
    
    def __str__(self):
        person_name = self.person.name if self.person else "Desconocido"
        return f"{person_name} - {self.get_result_display()} - {self.timestamp}"