"""URL routing for library app."""

from django.urls import path

from library import views

app_name = "library"

urlpatterns = [
    path("books/", views.book_catalog, name="book_catalog"),
    path("my-books/", views.my_borrowed_books, name="my_borrowed_books"),
    path("issue/", views.issue_book, name="issue_book"),
    path("return/<int:issue_id>/", views.return_book, name="return_book"),
]
