"""URL routing for CS Department Admin (HOD) operations."""

from django.urls import path

from academics import hod_views

app_name = "academics"

urlpatterns = [
    path("hod/dashboard/", hod_views.hod_dashboard, name="hod_dashboard"),
    path("hod/sessions/", hod_views.manage_sessions, name="manage_sessions"),
    path("hod/sessions/add/", hod_views.add_session, name="add_session"),
    path("hod/programs/", hod_views.manage_programs, name="manage_programs"),
    path("hod/programs/add/", hod_views.add_program, name="add_program"),
    path("hod/programs/<int:program_id>/deactivate/", hod_views.deactivate_program, name="deactivate_program"),
    path("hod/subjects/", hod_views.manage_subjects, name="manage_subjects"),
    path("hod/subjects/add/", hod_views.add_subject, name="add_subject"),
    path("hod/subjects/<int:subject_id>/deactivate/", hod_views.deactivate_subject, name="deactivate_subject"),
    path("hod/teachers/", hod_views.manage_teachers, name="manage_teachers"),
    path("hod/teachers/add/", hod_views.add_teacher, name="add_teacher"),
    path("hod/students/", hod_views.manage_students, name="manage_students"),
    path("hod/students/add/", hod_views.add_student, name="add_student"),
    path("hod/leaves/<int:leave_id>/review/", hod_views.review_leave, name="review_leave"),
    path("hod/feedback/<int:feedback_id>/reply/", hod_views.reply_feedback, name="reply_feedback"),
]
