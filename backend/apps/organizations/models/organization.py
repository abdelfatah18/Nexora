import uuid

from django.db import models
from django.utils.text import slugify

from common.models import TimeStampedMixin, UUIDMixin


class Organization(
    UUIDMixin,
    TimeStampedMixin,
    models.Model,
):
    name = models.CharField(
        max_length=255,
        db_index=True,
    )

    slug = models.SlugField(
        unique=True,
        db_index=True,
    )

    logo = models.ImageField(
        upload_to="organizations/logos/",
        blank=True,
        null=True,
    )

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
    )

    website = models.URLField(
        blank=True,
    )

    country = models.CharField(
        max_length=100,
        blank=True,
    )

    timezone = models.CharField(
        max_length=100,
        default="Africa/Cairo",
    )

    language = models.CharField(
        max_length=10,
        default="en",
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Organization"
        verbose_name_plural = "Organizations"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()

        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        # slugify() drops Arabic letters, so fall back to a random handle.
        base = slugify(self.name)[:40] or f"org-{uuid.uuid4().hex[:8]}"
        slug, counter = base, 2

        while Organization.objects.filter(slug=slug).exists():
            slug = f"{base}-{counter}"
            counter += 1

        return slug

    def __str__(self):
        return self.name