from django.test import TestCase
from rest_framework.test import APIClient

from apps.organizations.models import Membership, Organization


class AuthFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def _register(self, **extra):
        payload = {
            "email": "owner@clinic.com",
            "password": "Str0ng-pass-123",
            "first_name": "Sara",
            "organization_name": "عيادة النور",
            **extra,
        }
        return self.client.post("/api/v1/auth/register/", payload, format="json")

    def test_register_creates_owner_and_organization_with_arabic_name(self):
        res = self._register()
        self.assertEqual(res.status_code, 201, res.data)
        data = res.data["data"]
        self.assertIn("access", data)
        org = Organization.objects.get()
        self.assertEqual(org.name, "عيادة النور")
        self.assertTrue(org.slug.startswith("org-"))  # Arabic can't be slugified
        self.assertEqual(Membership.objects.get().role, "owner")

    def test_register_without_organization_is_allowed(self):
        res = self.client.post(
            "/api/v1/auth/register/",
            {"email": "a@b.com", "password": "Str0ng-pass-123"},
            format="json",
        )
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(Organization.objects.count(), 0)

    def test_duplicate_organization_names_get_unique_slugs(self):
        self._register()
        self._register(email="second@clinic.com")
        slugs = list(Organization.objects.values_list("slug", flat=True))
        self.assertEqual(len(set(slugs)), 2)

    def test_weak_password_rejected(self):
        res = self._register(password="12345678")
        self.assertEqual(res.status_code, 400)
        self.assertFalse(res.data["success"])

    def test_login_me_and_logout(self):
        self._register()
        res = self.client.post(
            "/api/v1/auth/login/",
            {"email": "owner@clinic.com", "password": "Str0ng-pass-123"},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        access, refresh = res.data["data"]["access"], res.data["data"]["refresh"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        me = self.client.get("/api/v1/auth/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["data"]["organizations"][0]["role"], "owner")

        out = self.client.post("/api/v1/auth/logout/", {"refresh": refresh}, format="json")
        self.assertEqual(out.status_code, 200)
        again = self.client.post("/api/v1/auth/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(again.status_code, 401)

    def test_wrong_password(self):
        self._register()
        res = self.client.post(
            "/api/v1/auth/login/",
            {"email": "owner@clinic.com", "password": "nope"},
            format="json",
        )
        self.assertEqual(res.status_code, 400)
        self.assertFalse(res.data["success"])

    def test_protected_endpoint_requires_auth(self):
        self.assertEqual(self.client.get("/api/v1/customers/").status_code, 401)
