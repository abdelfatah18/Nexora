from rest_framework import serializers

from apps.crm.models import Note


class NoteSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Note
        fields = ("id", "content", "author", "author_name", "created_at", "updated_at")
        read_only_fields = ("id", "author", "author_name", "created_at", "updated_at")

    def get_author_name(self, obj):
        full = f"{obj.author.first_name} {obj.author.last_name}".strip()
        return full or obj.author.email
