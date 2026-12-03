"""Tests for authentication, rate limiting, and strict RBAC isolation."""

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser


class RBACAndAuthTests(TestCase):
    def setUp(self):
        cache.clear()
        self.password = "StrongPass123!"
        self.admin_user = CustomUser.objects.create_user(
            email="hod@csdept.edu",
            password=self.password,
            role=CustomUser.Role.ADMIN,
            first_name="HOD",
            last_name="Admin",
        )
        self.teacher_user = CustomUser.objects.create_user(
            email="teacher@csdept.edu",
            password=self.password,
            role=CustomUser.Role.TEACHER,
            first_name="Ada",
            last_name="Lovelace",
        )
        self.student_user = CustomUser.objects.create_user(
            email="student@csdept.edu",
            password=self.password,
            role=CustomUser.Role.STUDENT,
            first_name="Alan",
            last_name="Turing",
        )

    def test_unauthenticated_user_redirected_to_login(self):
        for name in ("accounts:admin_dashboard", "accounts:teacher_dashboard", "accounts:student_dashboard"):
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 302)

    def test_role_isolation_admin_cannot_access_teacher_or_student(self):
        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(reverse("accounts:admin_dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts:teacher_dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("accounts:student_dashboard")).status_code, 403)

    def test_role_isolation_teacher_cannot_access_admin_or_student(self):
        self.client.force_login(self.teacher_user)
        self.assertEqual(self.client.get(reverse("accounts:teacher_dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts:admin_dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("accounts:student_dashboard")).status_code, 403)

    def test_role_isolation_student_cannot_access_admin_or_teacher(self):
        self.client.force_login(self.student_user)
        self.assertEqual(self.client.get(reverse("accounts:student_dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts:admin_dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("accounts:teacher_dashboard")).status_code, 403)

    def test_logout_requires_post(self):
        self.client.force_login(self.student_user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        resp = self.client.post(reverse("accounts:logout"))
        self.assertEqual(resp.status_code, 302)

    def test_login_rate_limiting(self):
        from django.contrib.auth.models import AnonymousUser
        from django.contrib.messages.storage.fallback import FallbackStorage
        from django.contrib.sessions.middleware import SessionMiddleware
        from django.test import RequestFactory

        from accounts.views import login_view

        factory = RequestFactory()
        url = reverse("accounts:login")

        def post_login(password):
            req = factory.post(url, {"email": "student@csdept.edu", "password": password})
            SessionMiddleware(lambda r: None).process_request(req)
            req.session.save()
            req._messages = FallbackStorage(req)
            req.user = AnonymousUser()
            return login_view(req)

        for _ in range(5):
            post_login("wrong")
        resp = post_login(self.password)
        self.assertEqual(resp.status_code, 429)

    def test_default_admin_path_hidden_and_security_headers_present(self):
        resp = self.client.get("/admin/")
        self.assertEqual(resp.status_code, 404)
        home = self.client.get(reverse("accounts:login"))
        self.assertEqual(home.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(home.headers.get("X-Content-Type-Options"), "nosniff")

    def test_spa_api_auth_flow(self):
        import json

        csrf_resp = self.client.get(reverse("accounts_api:csrf"))
        self.assertEqual(csrf_resp.status_code, 200)
        self.assertIn("csrftoken", csrf_resp.cookies)

        self.assertEqual(self.client.get(reverse("accounts_api:me")).status_code, 401)

        login_resp = self.client.post(
            reverse("accounts_api:login"),
            data=json.dumps({"email": "student@csdept.edu", "password": self.password}),
            content_type="application/json",
        )
        self.assertEqual(login_resp.status_code, 200)
        self.assertEqual(login_resp.json()["user"]["role"], "STUDENT")

        me_resp = self.client.get(reverse("accounts_api:me"))
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.json()["user"]["email"], "student@csdept.edu")

        logout_resp = self.client.post(reverse("accounts_api:logout"))
        self.assertEqual(logout_resp.status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts_api:me")).status_code, 401)
