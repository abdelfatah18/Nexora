from django.db import models

from common.models import (
    UUIDMixin,
    TimeStampedMixin,
)

from .customer import Customer


class Contact(
    UUIDMixin,
    TimeStampedMixin,
    models.Model,
):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="contacts",
    )

    label = models.CharField(
        max_length=50,
    )

    value = models.CharField(
        max_length=255,
    )

    is_primary = models.BooleanField(
        default=False,
    )

    def __str__(self):
        return self.value