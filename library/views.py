"""CS Department library views with atomic inventory updates and RBAC."""

from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from accounts.models import CustomUser
from accounts.permissions import role_required
from library.models import Book, BookIssue

DAILY_FINE_AMOUNT = Decimal("5.00")


@login_required
def book_catalog(request):
    books = list(
        Book.objects.filter(is_active=True).values(
            "id", "title", "author", "isbn", "category", "available_copies", "total_copies"
        )
    )
    return JsonResponse({"books": books})


@login_required
def my_borrowed_books(request):
    issues = list(
        BookIssue.objects.filter(borrower=request.user)
        .select_related("book")
        .values("id", "book__title", "book__isbn", "issued_date", "due_date", "returned_date", "status", "fine_amount")
    )
    return JsonResponse({"borrowed_books": issues})


@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TEACHER)
@require_POST
@transaction.atomic
def issue_book(request):
    book = Book.objects.select_for_update().filter(id=request.POST.get("book_id"), is_active=True).first()
    if not book:
        return JsonResponse({"error": "Book not found."}, status=404)
    if book.available_copies < 1:
        return JsonResponse({"error": "No copies available."}, status=400)

    borrower = CustomUser.objects.filter(id=request.POST.get("borrower_id"), is_active=True).first()
    if not borrower:
        return JsonResponse({"error": "Borrower not found."}, status=404)

    book.available_copies -= 1
    book.save(update_fields=["available_copies", "updated_at"])

    issue = BookIssue.objects.create(
        book=book,
        borrower=borrower,
        issued_by=request.user,
        due_date=date.today() + timedelta(days=14),
    )
    return JsonResponse({"issue_id": issue.id, "due_date": str(issue.due_date)}, status=201)


@role_required(CustomUser.Role.ADMIN, CustomUser.Role.TEACHER)
@require_POST
@transaction.atomic
def return_book(request, issue_id: int):
    issue = (
        BookIssue.objects.select_for_update()
        .select_related("book")
        .filter(id=issue_id, status__in=[BookIssue.Status.ISSUED, BookIssue.Status.OVERDUE])
        .first()
    )
    if not issue:
        return JsonResponse({"error": "Active book issue not found."}, status=404)

    today = date.today()
    overdue_days = max((today - issue.due_date).days, 0)
    issue.fine_amount = DAILY_FINE_AMOUNT * overdue_days
    issue.returned_date = today
    issue.status = BookIssue.Status.RETURNED
    issue.save(update_fields=["fine_amount", "returned_date", "status", "updated_at"])

    book = Book.objects.select_for_update().get(id=issue.book_id)
    book.available_copies += 1
    book.save(update_fields=["available_copies", "updated_at"])

    return JsonResponse({"issue_id": issue.id, "fine_amount": str(issue.fine_amount)})
