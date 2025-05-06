# access_is2/models.py

from datetime import date, datetime

from django.db import models
from django.template.defaultfilters import slugify


class Zone(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    slug_name = models.CharField(max_length=50, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super(Zone, self).save(*args, **kwargs)


class Access(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField()
    access_code = models.CharField(max_length=50)
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True)
    slug_name = models.CharField(max_length=50, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super(Access, self).save(*args, **kwargs)

    def has_access(self, rfid_code):
        try:
            zone = self.zone
            zone_groups = zone.group_set
            token = TokenID.objects.get(RFIDCode=rfid_code)
            for group in zone_groups.all():
                if token.RUT.groups.filter(id=group.id).exists() and not group.is_expired:
                    return True
            return False
        except Exception:
            return False


class Group(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    expiration_date = models.DateField(null=True)
    is_personal = models.BooleanField(default=False)
    zones = models.ManyToManyField(Zone, through="GroupHasAccessToZone")
    slug_name = models.CharField(max_length=50, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super(Group, self).save(*args, **kwargs)

    @property
    def is_expired(self):
        today = date.today()
        return self.expiration_date and self.expiration_date < today


class Person(models.Model):
    name = models.CharField(max_length=100)
    RUT = models.CharField(max_length=20, unique=True)
    email = models.CharField(max_length=50)
    is_student = models.PositiveSmallIntegerField()
    is_local = models.BooleanField(default=True)
    groups = models.ManyToManyField(Group, through="PersonBelongsToGroup")
    slug_name = models.CharField(max_length=100, blank=True)

    def save(self, *args, **kwargs):
        self.slug_name = slugify(self.name)
        super(Person, self).save(*args, **kwargs)


class Student(Person):
    is_regular = models.BooleanField()
    is_DCC = models.BooleanField()
    career_code = models.CharField(max_length=30)


class TokenID(models.Model):
    RUT = models.ForeignKey(Person, on_delete=models.CASCADE)
    RFIDCode = models.CharField(max_length=50, unique=True)
    is_token_enabled = models.BooleanField()


class PersonBelongsToGroup(models.Model):
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)


class GroupHasAccessToZone(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    is_active = models.BooleanField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["group", "zone"], name="No duplicated group-zone pairs"),
        ]


class LogUpdate(models.Model):
    now = datetime.now()
    day = models.CharField(max_length=50, default=now.strftime("%d/%m/%Y"))
    hour = models.CharField(max_length=50, default=now.strftime("%H:%M:%S"))
