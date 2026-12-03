"""Tests for leave, feedback, and notification user-scoped ownership."""

from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from leave_feedback.models import Notification


class LeaveFeedbackOwnershipTests(TestCase):
    def setUp(self):
        pw = "StrongPass123!"
        self.admin_user = CustomUser.objects.create_user(
            email="hod@csdept.edu", password=pw, role=CustomUser.Role.ADMIN, first_name="H", last_name="A"
        )
        self.s1 = CustomUser.objects.create_user(
            email="s1@csdept.edu", password=pw, role=CustomUser.Role.STUDENT, first_name="S", last_name="1"
        )
        self.s2 = CustomUser.objects.create_user(
            email="s2@csdept.edu", password=pw, role=CustomUser.Role.STUDENT, first_name="S", last_name="2"
        )
        self.notif_s1 = Notification.objects.create(recipient=self.s1, title="Exam", message="Tomorrow")

    def test_user_cannot_mark_another_users_notification_read(self):
        self.client.force_login(self.s2)
        resp = self.client.post(reverse("leave_feedback:mark_notification_read", args=[self.notif_s1.id]))
        self.assertEqual(resp.status_code, 404)
        self.notif_s1.refresh_from_db()
        self.assertFalse(self.notif_s1.is_read)

    def test_student_can_apply_leave_with_valid_dates(self):
        self.client.force_login(self.s1)
        bad = self.client.post(
            reverse("leave_feedback:apply_leave"),
            {"leave_type": "SICK", "start_date": "2026-09-10", "end_date": "2026-09-08", "reason": "Fever"},
        )
        self.assertEqual(bad.status_code, 400)
        ok = self.client.post(
            reverse("leave_feedback:apply_leave"),
            {"leave_type": "SICK", "start_date": "2026-09-10", "end_date": "2026-09-11", "reason": "Fever"},
        )
        self.assertEqual(ok.status_code, 201)
