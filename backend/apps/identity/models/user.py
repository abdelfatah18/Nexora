from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.identity.constants import LANGUAGE_CHOICES
from apps.identity.managers.user_manager import UserManager
from common.models import TimeStampedMixin, UUIDMixin


class User(
    UUIDMixin,
    TimeStampedMixin,
    AbstractUser,
):
    username = None

    email = models.EmailField(
        unique=True,
        db_index=True,
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
    )

    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
    )

    language = models.CharField(
        max_length=2,
        choices=LANGUAGE_CHOICES,
        default="en",
    )

    timezone = models.CharField(
        max_length=50,
        default="Africa/Cairo",
    )

    is_verified = models.BooleanField(
        default=False,
    )
    first_name = models.CharField(
    max_length=150,
    blank=True,
    )

    last_name = models.CharField(
        max_length=150,
        blank=True,
    )

    last_login_ip = models.GenericIPAddressField(
    null=True,
    blank=True,
    )

    last_login_device = models.CharField(
        max_length=255,
        blank=True,
    )

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.email