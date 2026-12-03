"""Admin registrations for attendance app."""

from django.contrib import admin

from attendance.models import Attendance, AttendanceRecord


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("subject", "session", "date", "taken_by")
    list_filter = ("session", "subject", "date")


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("attendance", "student", "status")
    list_filter = ("status",)
    search_fields = ("student__roll_number",)
