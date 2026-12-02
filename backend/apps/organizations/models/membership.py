from django.db import models

from apps.identity.models import User
from apps.organizations.constants import OrganizationRole
from apps.organizations.models.organization import Organization
from common.models import TimeStampedMixin, UUIDMixin
from apps.organizations.constants import (
    ROLE_CHOICES,
    OrganizationRole,
)

from apps.organizations.constants import ROLE_CHOICES
class Membership(
    UUIDMixin,
    TimeStampedMixin,
    models.Model,
):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    role = models.CharField(
    max_length=20,
    choices=ROLE_CHOICES,
    default="viewer",
)

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        unique_together = (
            "organization",
            "user",
        )

    def __str__(self):
        return f"{self.user.email} - {self.organization.name}"