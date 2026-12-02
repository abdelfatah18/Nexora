import re

from rest_framework import serializers

from apps.crm.models import Tag

HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "color", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_name(self, value):
        value = value.strip()
        organization = self.context["organization"]
        clash = Tag.objects.filter(organization=organization, name__iexact=value)
        if self.instance:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise serializers.ValidationError("A tag with this name already exists.")
        return value

    def validate_color(self, value):
        if not HEX_COLOR.match(value):
            raise serializers.ValidationError("Use a hex color like #2563eb.")
        return value
