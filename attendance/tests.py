"""Tests for teacher attendance views, RBAC, and object-level ownership (IDOR prevention)."""

import json
from datetime import date

from django.test import TestCase
from django.urls import reverse

from academics.models import AcademicSession, Program, Semester, Subject
from accounts.models import CustomUser, StudentProfile, TeacherProfile
from attendance.models import AttendanceRecord


class TeacherAttendanceTests(TestCase):
    def setUp(self):
        pw = "StrongPass123!"
        self.t1_user = CustomUser.objects.create_user(
            email="t1@csdept.edu", password=pw, role=CustomUser.Role.TEACHER, first_name="Ada", last_name="L"
        )
        self.t2_user = CustomUser.objects.create_user(
            email="t2@csdept.edu", password=pw, role=CustomUser.Role.TEACHER, first_name="Grace", last_name="H"
        )
        self.stu_user = CustomUser.objects.create_user(
            email="s1@csdept.edu", password=pw, role=CustomUser.Role.STUDENT, first_name="Alan", last_name="T"
        )
        self.t1 = TeacherProfile.objects.create(user=self.t1_user, employee_id="T01")
        self.t2 = TeacherProfile.objects.create(user=self.t2_user, employee_id="T02")
        self.session = AcademicSession.objects.create(
            name="2026-2027", start_date=date(2026, 7, 1), end_date=date(2027, 5, 31), is_current=True
        )
        self.program = Program.objects.create(code="BTECH-CS", name="B.Tech CS", duration_years=4)
        self.sem1 = Semester.objects.create(program=self.program, number=1, name="Semester 1")
        self.subject_t1 = Subject.objects.create(code="CS101", name="DSA", semester=self.sem1, teacher=self.t1)
        self.student = StudentProfile.objects.create(
            user=self.stu_user,
            roll_number="CS001",
            program=self.program,
            current_semester=self.sem1,
            session=self.session,
            admission_year=2026,
        )

    def test_student_cannot_access_teacher_attendance(self):
        self.client.force_login(self.stu_user)
        self.assertEqual(self.client.get(reverse("attendance:teacher_subjects")).status_code, 403)

    def test_teacher_cannot_access_other_teachers_subject(self):
        self.client.force_login(self.t2_user)
        resp = self.client.get(reverse("attendance:subject_students", args=[self.subject_t1.id]))
        self.assertEqual(resp.status_code, 404)

    def test_teacher_can_save_and_fetch_own_attendance(self):
        self.client.force_login(self.t1_user)
        payload = {
            "session_id": self.session.id,
            "subject_id": self.subject_t1.id,
            "date": "2026-08-10",
            "records": [{"student_id": self.student.id, "status": "PRESENT"}],
        }
        resp = self.client.post(
            reverse("attendance:save_attendance"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(AttendanceRecord.objects.count(), 1)

    def test_student_sees_only_own_attendance_summary(self):
        self.client.force_login(self.stu_user)
        resp = self.client.get(reverse("attendance:student_summary"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["roll_number"], "CS001")
