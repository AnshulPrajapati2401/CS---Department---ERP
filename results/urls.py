"""URL routing for results app."""

from django.urls import path

from results import student_views, teacher_views

app_name = "results"

urlpatterns = [
    path("teacher/assessments/create/", teacher_views.create_assessment, name="create_assessment"),
    path("teacher/save/", teacher_views.save_student_result, name="save_student_result"),
    path("teacher/assessments/<int:assessment_id>/results/", teacher_views.fetch_assessment_results, name="fetch_results"),
    path("student/my-results/", student_views.student_results_list, name="student_results"),
]
