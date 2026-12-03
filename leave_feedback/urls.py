"""URL routing for leave_feedback app."""

from django.urls import path

from leave_feedback import views

app_name = "leave_feedback"

urlpatterns = [
    path("leaves/", views.my_leaves, name="my_leaves"),
    path("leaves/apply/", views.apply_leave, name="apply_leave"),
    path("feedback/", views.my_feedback, name="my_feedback"),
    path("feedback/submit/", views.submit_feedback, name="submit_feedback"),
    path("notifications/", views.my_notifications, name="my_notifications"),
    path("notifications/<int:notification_id>/read/", views.mark_notification_read, name="mark_notification_read"),
]
