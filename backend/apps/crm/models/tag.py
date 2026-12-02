from django.db import models

from apps.organizations.models import Organization
from common.models import TimeStampedMixin, UUIDMixin


class Tag(
    UUIDMixin,
    TimeStampedMixin,
    models.Model,
):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="tags",
    )

    name = models.CharField(
        max_length=100,
    )

    color = models.CharField(
        max_length=7,
        default="#2563eb",
    )

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name"],
                name="uniq_tag_name_per_organization",
            ),
        ]

    def __str__(self):
        return self.name
