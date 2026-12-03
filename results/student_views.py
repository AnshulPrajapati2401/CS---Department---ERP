"""Student result views with strict RBAC and self-scoped queries."""

from django.http import JsonResponse

from accounts.permissions import student_required
from results.models import StudentResult


@student_required
def student_results_list(request):
    student = request.user.student_profile
    results = list(
        StudentResult.objects.filter(student=student)
        .select_related("assessment", "assessment__subject")
        .values(
            "assessment__subject__code",
            "assessment__subject__name",
            "assessment__title",
            "assessment__assessment_type",
            "assessment__max_marks",
            "marks_obtained",
            "remarks",
        )
    )
    return JsonResponse({"roll_number": student.roll_number, "results": results})
