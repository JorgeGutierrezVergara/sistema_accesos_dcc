# from rest_framework import serializers

# from accesos.models import Acceso, Group, Person


# class AccessSerializer(serializers.HyperlinkedModelSerializer):

#     has_access = serializers.SerializerMethodField()

#     class Meta:
#         model = Acceso
#         fields = ["access_code", "has_access"]
#         lookup_field = "access_code"

#     def get_has_access(self, obj):
#         request = self.context["request"]
#         rfid_code = request.query_params.get("rfid")
#         return obj.has_access(rfid_code)


# class PersonSerializer(serializers.HyperlinkedModelSerializer):
#     class Meta:
#         model = Person
#         fields = ["id", "name"]


# class GroupSerializer(serializers.HyperlinkedModelSerializer):
#     person_set = PersonSerializer(many=True, read_only=True)

#     class Meta:
#         model = Group
#         fields = ["person_set"]
