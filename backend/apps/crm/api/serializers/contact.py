from rest_framework import serializers

from apps.crm.models import Contact


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ("id", "label", "value", "is_primary", "created_at")
        read_only_fields = ("id", "created_at")
