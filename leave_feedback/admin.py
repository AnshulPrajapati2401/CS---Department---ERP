"""Admin registrations for leave_feedback app."""

from django.contrib import admin

from leave_feedback.models import Feedback, LeaveRequest, Notification


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ("applicant", "leave_type", "start_date", "end_date", "status")
    list_filter = ("status", "leave_type")
    search_fields = ("applicant__email",)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("sender", "subject_line", "created_at", "replied_at")
    search_fields = ("sender__email", "subject_line")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("recipient", "title", "is_read", "created_at")
    list_filter = ("is_read",)
    search_fields = ("recipient__email", "title")
