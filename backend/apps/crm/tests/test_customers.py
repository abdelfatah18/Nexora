from django.test import TestCase

from apps.crm.models import Customer, Tag
from apps.organizations.constants import OrganizationRole
from common.testing.factories import add_member, client_for, make_org, make_user

PAYLOAD = {"first_name": "Ahmed", "phone": "01000000000"}


class TenantIsolationTests(TestCase):
    def setUp(self):
        self.owner_a = make_user()
        self.org_a = make_org("A", self.owner_a)
        self.owner_b = make_user()
        self.org_b = make_org("B", self.owner_b)
        self.a = client_for(self.owner_a)
        self.b = client_for(self.owner_b)

    def test_customer_lists_are_isolated(self):
        self.a.post("/api/v1/customers/", PAYLOAD, format="json")
        self.assertEqual(self.a.get("/api/v1/customers/").data["pagination"]["count"], 1)
        self.assertEqual(self.b.get("/api/v1/customers/").data["pagination"]["count"], 0)

    def test_cannot_read_or_modify_other_tenants_customer(self):
        cid = self.a.post("/api/v1/customers/", PAYLOAD, format="json").data["data"]["id"]
        url = f"/api/v1/customers/{cid}/"
        self.assertEqual(self.b.get(url).status_code, 404)
        self.assertEqual(self.b.patch(url, {"first_name": "x"}, format="json").status_code, 404)
        self.assertEqual(self.b.delete(url).status_code, 404)
        self.assertEqual(self.b.get(f"{url}notes/").status_code, 404)

    def test_cannot_attach_other_tenants_tag(self):
        tag_b = Tag.objects.create(organization=self.org_b, name="vip")
        res = self.a.post(
            "/api/v1/customers/", {**PAYLOAD, "tags": [str(tag_b.id)]}, format="json"
        )
        self.assertEqual(res.status_code, 400)

    def test_cannot_assign_user_from_other_tenant(self):
        res = self.a.post(
            "/api/v1/customers/",
            {**PAYLOAD, "assigned_to": str(self.owner_b.id)},
            format="json",
        )
        self.assertEqual(res.status_code, 400)

    def test_same_tag_name_allowed_in_different_orgs(self):
        self.assertEqual(self.a.post("/api/v1/tags/", {"name": "VIP"}, format="json").status_code, 201)
        self.assertEqual(self.b.post("/api/v1/tags/", {"name": "VIP"}, format="json").status_code, 201)
        self.assertEqual(self.a.post("/api/v1/tags/", {"name": "vip"}, format="json").status_code, 400)

    def test_user_without_organization_gets_403_not_500(self):
        res = client_for(make_user()).get("/api/v1/customers/")
        self.assertEqual(res.status_code, 403)

    def test_multi_org_user_must_choose_and_cannot_use_foreign_org(self):
        org_c = make_org("C", self.owner_a)
        self.assertEqual(self.a.get("/api/v1/customers/").status_code, 400)
        self.assertEqual(client_for(self.owner_a, org_c).get("/api/v1/customers/").status_code, 200)
        self.assertEqual(client_for(self.owner_a, self.org_b).get("/api/v1/customers/").status_code, 403)


class RolePermissionTests(TestCase):
    def setUp(self):
        owner = make_user()
        self.org = make_org("A", owner)
        self.owner = client_for(owner)
        self.viewer = client_for(add_member(self.org, OrganizationRole.VIEWER)[0])
        self.agent = client_for(add_member(self.org, OrganizationRole.AGENT)[0])
        self.manager = client_for(add_member(self.org, OrganizationRole.MANAGER)[0])
        self.cid = self.owner.post("/api/v1/customers/", PAYLOAD, format="json").data["data"]["id"]

    def test_viewer_is_read_only(self):
        self.assertEqual(self.viewer.get("/api/v1/customers/").status_code, 200)
        self.assertEqual(self.viewer.post("/api/v1/customers/", PAYLOAD, format="json").status_code, 403)
        self.assertEqual(self.viewer.patch(f"/api/v1/customers/{self.cid}/", {"first_name": "x"}, format="json").status_code, 403)

    def test_agent_can_edit_but_not_delete(self):
        url = f"/api/v1/customers/{self.cid}/"
        self.assertEqual(self.agent.patch(url, {"first_name": "Omar"}, format="json").status_code, 200)
        self.assertEqual(self.agent.delete(url).status_code, 403)

    def test_manager_delete_is_soft(self):
        url = f"/api/v1/customers/{self.cid}/"
        self.assertEqual(self.manager.delete(url).status_code, 200)
        self.assertEqual(self.owner.get(url).status_code, 404)
        self.assertEqual(self.owner.get("/api/v1/customers/").data["pagination"]["count"], 0)
        self.assertTrue(Customer.all_objects.get(id=self.cid).is_deleted)


class ListingTests(TestCase):
    def setUp(self):
        owner = make_user()
        self.org = make_org("A", owner)
        self.api = client_for(owner)
        for i in range(25):
            self.api.post(
                "/api/v1/customers/",
                {"first_name": f"Client{i:02d}", "phone": f"0100000{i:04d}",
                 "status": "active" if i % 2 else "lead"},
                format="json",
            )

    def test_pagination(self):
        res = self.api.get("/api/v1/customers/")
        self.assertEqual(len(res.data["data"]), 20)
        self.assertEqual(res.data["pagination"]["count"], 25)
        page2 = self.api.get("/api/v1/customers/?page=2")
        self.assertEqual(len(page2.data["data"]), 5)

    def test_search_and_filter_and_ordering(self):
        self.assertEqual(self.api.get("/api/v1/customers/?q=Client07").data["pagination"]["count"], 1)
        self.assertEqual(self.api.get("/api/v1/customers/?status=active").data["pagination"]["count"], 12)
        first = self.api.get("/api/v1/customers/?ordering=first_name").data["data"][0]
        self.assertEqual(first["first_name"], "Client00")


class NotesContactsTests(TestCase):
    def setUp(self):
        owner = make_user()
        self.org = make_org("A", owner)
        self.owner = client_for(owner)
        self.agent_user, _ = add_member(self.org, OrganizationRole.AGENT)
        self.agent = client_for(self.agent_user)
        self.cid = self.owner.post("/api/v1/customers/", PAYLOAD, format="json").data["data"]["id"]

    def test_notes_crud_and_authorship_rule(self):
        base = f"/api/v1/customers/{self.cid}/notes/"
        nid = self.owner.post(base, {"content": "called"}, format="json").data["data"]["id"]
        # another agent cannot edit someone else's note
        self.assertEqual(self.agent.patch(f"{base}{nid}/", {"content": "x"}, format="json").status_code, 403)
        # the owner (manager+) can
        self.assertEqual(self.owner.patch(f"{base}{nid}/", {"content": "updated"}, format="json").status_code, 200)
        self.assertEqual(self.owner.get(base).data["pagination"]["count"], 1)
        self.assertEqual(self.owner.delete(f"{base}{nid}/").status_code, 200)

    def test_only_one_primary_contact(self):
        base = f"/api/v1/customers/{self.cid}/contacts/"
        first = self.owner.post(base, {"label": "work", "value": "a@x.com", "is_primary": True}, format="json").data["data"]["id"]
        self.owner.post(base, {"label": "mobile", "value": "0100", "is_primary": True}, format="json")
        contacts = self.owner.get(base).data["data"]
        self.assertEqual(sum(c["is_primary"] for c in contacts), 1)
        self.assertFalse(next(c for c in contacts if c["id"] == first)["is_primary"])
