from django.db import models

from apps.identity.models import User
from common.models import (
    UUIDMixin,
    TimeStampedMixin,
)

from .customer import Customer


class Note(
    UUIDMixin,
    TimeStampedMixin,
    models.Model,
):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="customer_notes",
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
    )

    content = models.TextField()

    def __str__(self):
        return self.content[:40]