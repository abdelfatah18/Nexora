from django.db import models

from common.models import (
    UUIDMixin,
    TimeStampedMixin,
    SoftDeleteMixin,
    ActiveManager,
    AllObjectsManager,
)

from apps.identity.models import User
from apps.organizations.models import Organization

from apps.crm.constants import (
    CustomerStatus,
    CustomerSource,
)


class Customer(
    UUIDMixin,
    TimeStampedMixin,
    SoftDeleteMixin,
    models.Model,
):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="customers",
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="customers",
        null=True,
        blank=True,
    )

    first_name = models.CharField(
        max_length=100,
    )

    last_name = models.CharField(
        max_length=100,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
    )

    company = models.CharField(
        max_length=255,
        blank=True,
    )

    job_title = models.CharField(
        max_length=255,
        blank=True,
    )

    source = models.CharField(
        max_length=30,
        choices=CustomerSource.choices,
        default=CustomerSource.OTHER,
    )

    status = models.CharField(
        max_length=30,
        choices=CustomerStatus.choices,
        default=CustomerStatus.LEAD,
    )

    ai_summary = models.TextField(
        blank=True,
    )

    lead_score = models.PositiveIntegerField(
        default=0,
    )

    last_contact_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    tags = models.ManyToManyField(
        "crm.Tag",
        blank=True,
        related_name="customers",
    )

    # ``objects`` hides soft-deleted rows; use ``all_objects`` to see them.
    objects = ActiveManager()
    all_objects = AllObjectsManager()

    class Meta:
        ordering = [
            "-created_at",
        ]

        indexes = [
            models.Index(fields=["organization"]),
            models.Index(fields=["email"]),
            models.Index(fields=["phone"]),
            models.Index(fields=["status"]),
            models.Index(fields=["lead_score"]),
        ]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return self.full_name