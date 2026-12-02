from django.test import TestCase

from apps.organizations.constants import OrganizationRole
from apps.organizations.models import Membership
from common.testing.factories import add_member, client_for, make_org, make_user


class MembershipTests(TestCase):
    def setUp(self):
        self.owner_user = make_user()
        self.org = make_org("A", self.owner_user)
        self.owner = client_for(self.owner_user)
        self.admin_user, self.admin_m = add_member(self.org, OrganizationRole.ADMIN)
        self.admin = client_for(self.admin_user)
        self.agent_user, self.agent_m = add_member(self.org, OrganizationRole.AGENT)
        self.agent = client_for(self.agent_user)
        self.owner_m = Membership.objects.get(user=self.owner_user)
        self.base = f"/api/v1/organizations/{self.org.id}/members/"

    def test_agent_cannot_list_members(self):
        self.assertEqual(self.agent.get(self.base).status_code, 403)

    def test_admin_can_change_agent_role(self):
        res = self.admin.patch(f"{self.base}{self.agent_m.id}/", {"role": "manager"}, format="json")
        self.assertEqual(res.status_code, 200)

    def test_admin_cannot_touch_owner_or_grant_owner(self):
        self.assertEqual(self.admin.patch(f"{self.base}{self.owner_m.id}/", {"role": "agent"}, format="json").status_code, 403)
        self.assertEqual(self.admin.patch(f"{self.base}{self.agent_m.id}/", {"role": "owner"}, format="json").status_code, 403)

    def test_last_owner_is_protected(self):
        self.assertEqual(self.owner.patch(f"{self.base}{self.owner_m.id}/", {"role": "admin"}, format="json").status_code, 400)
        self.assertEqual(self.owner.delete(f"{self.base}{self.owner_m.id}/").status_code, 400)

    def test_remove_member_revokes_access(self):
        self.assertEqual(self.owner.delete(f"{self.base}{self.agent_m.id}/").status_code, 200)
        self.assertEqual(client_for(self.agent_user).get("/api/v1/customers/").status_code, 403)

    def test_current_org_patch_admin_only(self):
        self.assertEqual(self.agent.patch("/api/v1/organizations/current/", {"phone": "1"}, format="json").status_code, 403)
        self.assertEqual(self.admin.patch("/api/v1/organizations/current/", {"phone": "1"}, format="json").status_code, 200)

    def test_user_can_create_additional_organization(self):
        res = client_for(self.agent_user).post("/api/v1/organizations/", {"name": "Second"}, format="json")
        self.assertEqual(res.status_code, 201)
