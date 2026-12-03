"""Admin registrations for academics app."""

from django.contrib import admin

from academics.models import AcademicSession, Program, Semester, Subject


@admin.register(AcademicSession)
class AcademicSessionAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date", "is_current")
    list_filter = ("is_current",)


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "duration_years", "is_active")
    list_filter = ("is_active",)
    search_fields = ("code", "name")


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ("program", "number", "name")
    list_filter = ("program",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "semester", "teacher", "credits", "subject_type", "is_active")
    list_filter = ("semester", "subject_type", "is_active")
    search_fields = ("code", "name")
