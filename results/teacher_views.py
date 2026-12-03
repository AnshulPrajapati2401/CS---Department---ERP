"""Teacher assessment and result views with strict RBAC and ownership checks."""

from decimal import Decimal, InvalidOperation

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from academics.models import AcademicSession, Subject
from accounts.models import StudentProfile
from accounts.permissions import teacher_required
from results.models import Assessment, StudentResult


@teacher_required
@require_POST
def create_assessment(request):
    teacher = request.user.teacher_profile
    subject = Subject.objects.filter(
        id=request.POST.get("subject_id"), teacher=teacher, is_active=True
    ).first()
    if not subject:
        return JsonResponse({"error": "Subject not found or not assigned to you."}, status=404)
    session = get_object_or_404(AcademicSession, id=request.POST.get("session_id"))
    title = request.POST.get("title", "").strip()
    assessment_type = request.POST.get("assessment_type", Assessment.AssessmentType.INTERNAL).upper()

    if not title:
        return JsonResponse({"error": "Title is required."}, status=400)
    if assessment_type not in {c for c, _ in Assessment.AssessmentType.choices}:
        return JsonResponse({"error": "Invalid assessment type."}, status=400)

    try:
        max_marks = Decimal(request.POST.get("max_marks", ""))
    except (InvalidOperation, TypeError):
        return JsonResponse({"error": "Invalid max_marks."}, status=400)
    if max_marks <= 0:
        return JsonResponse({"error": "max_marks must be greater than 0."}, status=400)

    assessment, created = Assessment.objects.get_or_create(
        subject=subject,
        session=session,
        title=title,
        defaults={"assessment_type": assessment_type, "max_marks": max_marks},
    )
    if not created:
        return JsonResponse({"error": "Assessment with this title already exists."}, status=400)
    return JsonResponse({"id": assessment.id, "title": assessment.title}, status=201)


@teacher_required
@require_POST
def save_student_result(request):
    teacher = request.user.teacher_profile
    assessment = get_object_or_404(
        Assessment, id=request.POST.get("assessment_id"), subject__teacher=teacher
    )
    student = StudentProfile.objects.filter(
        id=request.POST.get("student_id"),
        current_semester=assessment.subject.semester,
        user__is_active=True,
    ).first()
    if not student:
        return JsonResponse({"error": "Student not enrolled in this subject's semester."}, status=400)

    try:
        marks = Decimal(request.POST.get("marks_obtained", ""))
    except (InvalidOperation, TypeError):
        return JsonResponse({"error": "Invalid marks_obtained."}, status=400)

    if marks < 0 or marks > assessment.max_marks:
        return JsonResponse(
            {"error": f"marks_obtained must be between 0 and {assessment.max_marks}."},
            status=400,
        )

    result, _ = StudentResult.objects.update_or_create(
        assessment=assessment,
        student=student,
        defaults={
            "marks_obtained": marks,
            "entered_by": teacher,
            "remarks": request.POST.get("remarks", "")[:255],
        },
    )
    return JsonResponse({"id": result.id, "marks_obtained": str(result.marks_obtained)}, status=201)


@teacher_required
def fetch_assessment_results(request, assessment_id: int):
    teacher = request.user.teacher_profile
    assessment = get_object_or_404(Assessment, id=assessment_id, subject__teacher=teacher)
    results = list(
        assessment.results.select_related("student").values(
            "student_id", "student__roll_number", "marks_obtained", "remarks"
        )
    )
    return JsonResponse({"assessment_id": assessment.id, "results": results})
