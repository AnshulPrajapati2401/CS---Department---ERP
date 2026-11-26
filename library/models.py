"""CS Department library inventory and book issue tracking."""

from django.conf import settings
from django.db import models
from django.db.models import F, Q

from core.models import SoftDeleteModel, TimeStampedModel


class Book(SoftDeleteModel):
    """Book in the CS Department library."""

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True, db_index=True)
    category = models.CharField(max_length=80)
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["title"]
        constraints = [
            models.CheckConstraint(
                condition=Q(available_copies__gte=0) & Q(available_copies__lte=F("total_copies")),
                name="valid_available_book_copies",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.title} [{self.isbn}]"


class BookIssue(TimeStampedModel):
    """Tracks a book issued to a CS Department borrower."""

    class Status(models.TextChoices):
        ISSUED = "ISSUED", "Issued"
        RETURNED = "RETURNED", "Returned"
        OVERDUE = "OVERDUE", "Overdue"

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name="issues",
    )
    borrower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="borrowed_books",
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="issued_books",
    )
    issued_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    returned_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ISSUED,
        db_index=True,
    )
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    class Meta:
        ordering = ["-issued_date"]
        constraints = [
            models.CheckConstraint(
                condition=Q(fine_amount__gte=0),
                name="non_negative_library_fine",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.book.title} -> {self.borrower} ({self.status})"
