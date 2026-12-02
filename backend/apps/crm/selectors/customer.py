from django.db.models import Q
from django.shortcuts import get_object_or_404

from apps.crm.models import Customer

ALLOWED_ORDERING = {
    "created_at",
    "-created_at",
    "first_name",
    "-first_name",
    "lead_score",
    "-lead_score",
    "last_contact_at",
    "-last_contact_at",
}


class CustomerSelector:

    @staticmethod
    def _base():
        return Customer.objects.select_related(
            "assigned_to", "organization"
        ).prefetch_related("tags")

    @classmethod
    def list(cls, organization, params=None):
        params = params or {}
        qs = cls._base().filter(organization=organization)

        search = (params.get("q") or "").strip()
        if search:
            qs = qs.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(email__icontains=search)
                | Q(phone__icontains=search)
                | Q(company__icontains=search)
            )

        for field in ("status", "source", "assigned_to"):
            value = params.get(field)
            if value:
                qs = qs.filter(**{field: value})

        tag = params.get("tag")
        if tag:
            qs = qs.filter(tags__id=tag, tags__organization=organization)

        ordering = params.get("ordering")
        if ordering in ALLOWED_ORDERING:
            qs = qs.order_by(ordering)

        return qs.distinct()

    @classmethod
    def get(cls, customer_id, organization):
        return get_object_or_404(
            cls._base().prefetch_related("contacts"),
            id=customer_id,
            organization=organization,
        )
