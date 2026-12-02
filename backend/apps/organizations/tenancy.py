"""Resolve which organization (tenant) a request is acting on.

Rules:
* ``X-Organization-ID`` header selects the organization explicitly.
* Without the header, a user with exactly one active membership uses it.
* A user with several memberships MUST send the header.
"""
import uuid

from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.organizations.models import Membership

ORGANIZATION_HEADER = "HTTP_X_ORGANIZATION_ID"


def resolve_membership(request):
    memberships = Membership.objects.select_related("organization").filter(
        user=request.user,
        is_active=True,
        organization__is_active=True,
    )

    raw_id = request.META.get(ORGANIZATION_HEADER)

    if raw_id:
        try:
            organization_id = uuid.UUID(str(raw_id))
        except ValueError:
            raise ValidationError({"X-Organization-ID": "Invalid organization id."})

        membership = memberships.filter(organization_id=organization_id).first()
        if membership is None:
            raise PermissionDenied("You are not a member of this organization.")
        return membership

    memberships = list(memberships[:2])

    if not memberships:
        raise PermissionDenied(
            "You do not belong to any organization yet.",
            code="no_organization",
        )

    if len(memberships) > 1:
        raise ValidationError(
            {"X-Organization-ID": "Header required: you belong to several organizations."}
        )

    return memberships[0]
