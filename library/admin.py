"""Admin registrations for library app."""

from django.contrib import admin

from library.models import Book, BookIssue


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "isbn", "category", "available_copies", "total_copies", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("title", "author", "isbn")


@admin.register(BookIssue)
class BookIssueAdmin(admin.ModelAdmin):
    list_display = ("book", "borrower", "issued_date", "due_date", "status", "fine_amount")
    list_filter = ("status",)
    search_fields = ("book__isbn", "borrower__email")
