from rest_framework import serializers

from apps.crm.api.serializers.contact import ContactSerializer
from apps.crm.api.serializers.tag import TagSerializer
from apps.crm.models import Customer, Tag
from apps.identity.models import User


class CustomerSerializer(serializers.ModelSerializer):
    """Needs ``context["organization"]`` so tags and assignees stay in-tenant."""

    full_name = serializers.ReadOnlyField()
    tags = serializers.PrimaryKeyRelatedField(
        many=True, required=False, queryset=Tag.objects.none()
    )
    tag_details = TagSerializer(source="tags", many=True, read_only=True)
    assigned_to = serializers.PrimaryKeyRelatedField(
        required=False, allow_null=True, queryset=User.objects.none()
    )

    class Meta:
        model = Customer
        fields = (
            "id",
            "organization",
            "assigned_to",
            "first_name",
            "last_name",
            "full_name",
            "email",
            "phone",
            "company",
            "job_title",
            "source",
            "status",
            "lead_score",
            "ai_summary",
            "last_contact_at",
            "tags",
            "tag_details",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "organization",
            "lead_score",
            "ai_summary",
            "last_contact_at",
            "created_at",
            "updated_at",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        organization = self.context.get("organization")
        if organization is not None:
            self.fields["tags"].child_relation.queryset = Tag.objects.filter(
                organization=organization
            )
            self.fields["assigned_to"].queryset = User.objects.filter(
                memberships__organization=organization,
                memberships__is_active=True,
            )


class CustomerDetailSerializer(CustomerSerializer):
    contacts = ContactSerializer(many=True, read_only=True)

    class Meta(CustomerSerializer.Meta):
        fields = CustomerSerializer.Meta.fields + ("contacts",)
