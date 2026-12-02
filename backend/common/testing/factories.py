from rest_framework.test import APIClient

from apps.identity.models import User
from apps.organizations.constants import OrganizationRole
from apps.organizations.models import Membership, Organization

_counter = 0


def make_user(email=None, password="Str0ng-pass-123", **extra):
    global _counter
    _counter += 1
    return User.objects.create_user(
        email=email or f"user{_counter}@example.com", password=password, **extra
    )


def make_org(name="Acme", owner=None, role=OrganizationRole.OWNER):
    org = Organization.objects.create(name=name)
    if owner:
        Membership.objects.create(organization=org, user=owner, role=role)
    return org


def add_member(org, role=OrganizationRole.AGENT, user=None):
    user = user or make_user()
    membership = Membership.objects.create(organization=org, user=user, role=role)
    return user, membership


def client_for(user, organization=None):
    client = APIClient()
    client.force_authenticate(user)
    if organization is not None:
        client.credentials(HTTP_X_ORGANIZATION_ID=str(organization.id))
    return client
