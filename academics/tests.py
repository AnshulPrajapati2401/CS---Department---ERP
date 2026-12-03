"""Tests for CS Department Admin (HOD) views, RBAC, and POST-only mutations."""

from datetime import date

from django.test import TestCase
from django.urls import reverse

from academics.models import AcademicSession, Program, Semester, Subject
from accounts.models import CustomUser, StudentProfile, TeacherProfile


class HODViewsAndRBACTests(TestCase):
    def setUp(self):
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
        self.session = AcademicSession.objects.create(
            name="2026-2027",
            start_date=date(2026, 7, 1),
            end_date=date(2027, 5, 31),
            is_current=True,
        )
        self.program = Program.objects.create(code="BTECH-CS", name="B.Tech CS", duration_years=4)
        self.semester = Semester.objects.create(program=self.program, number=1, name="Semester 1")

    def test_non_admin_cannot_access_hod_endpoints(self):
        for user in (self.teacher_user, self.student_user):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse("academics:hod_dashboard")).status_code, 403)
            self.assertEqual(self.client.post(reverse("academics:add_program"), {"code": "X", "name": "X"}).status_code, 403)

    def test_admin_can_create_teacher_and_student_atomically(self):
        self.client.force_login(self.admin_user)
        resp_t = self.client.post(
            reverse("academics:add_teacher"),
            {
                "email": "prof@csdept.edu",
                "first_name": "Grace",
                "last_name": "Hopper",
                "password": self.password,
                "employee_id": "CS-T-01",
                "designation": "Professor",
            },
        )
        self.assertEqual(resp_t.status_code, 201)
        self.assertTrue(TeacherProfile.objects.filter(employee_id="CS-T-01").exists())

        resp_s = self.client.post(
            reverse("academics:add_student"),
            {
                "email": "stu2@csdept.edu",
                "first_name": "Linus",
                "last_name": "Torvalds",
                "password": self.password,
                "roll_number": "CS2026-001",
                "program": self.program.id,
                "current_semester": self.semester.id,
                "session": self.session.id,
                "division": "A",
                "admission_year": 2026,
            },
        )
        self.assertEqual(resp_s.status_code, 201)
        self.assertTrue(StudentProfile.objects.filter(roll_number="CS2026-001").exists())

    def test_deactivate_program_requires_post(self):
        self.client.force_login(self.admin_user)
        url = reverse("academics:deactivate_program", args=[self.program.id])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 200)
        self.program.refresh_from_db()
        self.assertFalse(self.program.is_active)
