"""URL routing for attendance app."""

from django.urls import path

from attendance import student_views, teacher_views

app_name = "attendance"

urlpatterns = [
    path("teacher/subjects/", teacher_views.teacher_subjects, name="teacher_subjects"),
    path("teacher/subjects/<int:subject_id>/students/", teacher_views.get_subject_students, name="subject_students"),
    path("teacher/save/", teacher_views.save_attendance, name="save_attendance"),
    path("teacher/records/<int:attendance_id>/", teacher_views.get_attendance_records, name="attendance_records"),
    path("student/summary/", student_views.student_attendance_summary, name="student_summary"),
    path("student/detail/", student_views.student_attendance_detail, name="student_detail"),
]
