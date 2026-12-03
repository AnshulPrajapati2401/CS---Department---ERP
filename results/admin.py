"""Admin registrations for results app."""

from django.contrib import admin

from results.models import Assessment, StudentResult


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("subject", "session", "title", "assessment_type", "max_marks", "conducted_date")
    list_filter = ("assessment_type", "session", "subject")
    search_fields = ("title", "subject__code")


@admin.register(StudentResult)
class StudentResultAdmin(admin.ModelAdmin):
    list_display = ("student", "assessment", "marks_obtained", "entered_by")
    search_fields = ("student__roll_number", "assessment__title")
