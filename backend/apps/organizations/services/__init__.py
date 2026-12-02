from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.organizations.constants import ROLE_RANK, OrganizationRole
from apps.organizations.models import Membership, Organization


class OrganizationService:

    @staticmethod
    @transaction.atomic
    def create(owner, validated_data):
        organization = Organization.objects.create(**validated_data)

        Membership.objects.create(
            organization=organization,
            user=owner,
            role=OrganizationRole.OWNER,
        )

        return organization

    @staticmethod
    def update(organization, validated_data):
        for key, value in validated_data.items():
            setattr(organization, key, value)
        organization.save()
        return organization


class MembershipService:
    """Role changes and removals, with the guard rails a SaaS needs."""

    @staticmethod
    def _owner_count(organization_id):
        return Membership.objects.filter(
            organization_id=organization_id,
            role=OrganizationRole.OWNER,
            is_active=True,
        ).count()

    @classmethod
    def _check_can_touch(cls, actor, target):
        if target.role == OrganizationRole.OWNER and actor.role != OrganizationRole.OWNER:
            raise PermissionDenied("Only an owner can modify an owner.")
        if ROLE_RANK[target.role] > ROLE_RANK[actor.role]:
            raise PermissionDenied("You cannot modify a member above your role.")

    @classmethod
    @transaction.atomic
    def change_role(cls, actor, target, new_role):
        cls._check_can_touch(actor, target)

        if new_role == OrganizationRole.OWNER and actor.role != OrganizationRole.OWNER:
            raise PermissionDenied("Only an owner can grant the owner role.")

        if (
            target.role == OrganizationRole.OWNER
            and new_role != OrganizationRole.OWNER
            and cls._owner_count(target.organization_id) <= 1
        ):
            raise ValidationError("An organization must keep at least one owner.")

        target.role = new_role
        target.save(update_fields=["role", "updated_at"])
        return target

    @classmethod
    @transaction.atomic
    def remove(cls, actor, target):
        cls._check_can_touch(actor, target)

        if (
            target.role == OrganizationRole.OWNER
            and cls._owner_count(target.organization_id) <= 1
        ):
            raise ValidationError("An organization must keep at least one owner.")

        target.is_active = False
        target.save(update_fields=["is_active", "updated_at"])
