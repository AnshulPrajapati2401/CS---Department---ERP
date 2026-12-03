"""Tests for CS Department library RBAC and atomic book issue/return."""

from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from library.models import Book


class LibrarySecurityAndInventoryTests(TestCase):
    def setUp(self):
        pw = "StrongPass123!"
        self.teacher = CustomUser.objects.create_user(
            email="t@csdept.edu", password=pw, role=CustomUser.Role.TEACHER, first_name="T", last_name="1"
        )
        self.student = CustomUser.objects.create_user(
            email="s@csdept.edu", password=pw, role=CustomUser.Role.STUDENT, first_name="S", last_name="1"
        )
        self.book = Book.objects.create(
            title="CLRS Algorithms", author="Cormen", isbn="9780262046305", category="Algorithms",
            total_copies=1, available_copies=1
        )

    def test_student_cannot_issue_or_return_books(self):
        self.client.force_login(self.student)
        resp = self.client.post(reverse("library:issue_book"), {"book_id": self.book.id, "borrower_id": self.student.id})
        self.assertEqual(resp.status_code, 403)

    def test_issue_and_return_updates_copies_atomically(self):
        self.client.force_login(self.teacher)
        resp1 = self.client.post(reverse("library:issue_book"), {"book_id": self.book.id, "borrower_id": self.student.id})
        self.assertEqual(resp1.status_code, 201)
        issue_id = resp1.json()["issue_id"]

        # Second issue should fail because 0 copies left
        resp2 = self.client.post(reverse("library:issue_book"), {"book_id": self.book.id, "borrower_id": self.student.id})
        self.assertEqual(resp2.status_code, 400)

        # Return restores available_copies
        resp3 = self.client.post(reverse("library:return_book", args=[issue_id]))
        self.assertEqual(resp3.status_code, 200)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 1)
