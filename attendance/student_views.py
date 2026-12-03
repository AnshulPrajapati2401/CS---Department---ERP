"""Student attendance views with strict RBAC and self-scoped queries."""

from datetime import date

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from academics.models import Subject
from accounts.permissions import student_required
from attendance.models import AttendanceRecord


@student_required
def student_attendance_summary(request):
    student = request.user.student_profile
    subjects = Subject.objects.filter(semester=student.current_semester, is_active=True)
    summary = []
    for subj in subjects:
        qs = AttendanceRecord.objects.filter(student=student, attendance__subject=subj)
        total = qs.count()
        present = qs.filter(status__in=[AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.LATE]).count()
        pct = round((present / total) * 100, 2) if total > 0 else 0.0
        summary.append(
            {
                "subject_id": subj.id,
                "subject_code": subj.code,
                "subject_name": subj.name,
                "total_classes": total,
                "present_classes": present,
                "percentage": pct,
            }
        )
    return JsonResponse({"roll_number": student.roll_number, "summary": summary})


@student_required
@require_POST
def student_attendance_detail(request):
    student = request.user.student_profile
    subject = Subject.objects.filter(
        id=request.POST.get("subject_id"),
        semester=student.current_semester,
        is_active=True,
    ).first()
    if not subject:
        return JsonResponse({"error": "Subject not found for your semester."}, status=404)

    try:
        start_date = date.fromisoformat(request.POST.get("start_date", ""))
        end_date = date.fromisoformat(request.POST.get("end_date", ""))
    except ValueError:
        return JsonResponse({"error": "Invalid date format (YYYY-MM-DD)."}, status=400)

    records = list(
        AttendanceRecord.objects.filter(
            student=student,
            attendance__subject=subject,
            attendance__date__range=(start_date, end_date),
        )
        .select_related("attendance")
        .order_by("attendance__date")
        .values("attendance__date", "status", "remarks")
    )
    return JsonResponse({"subject_code": subject.code, "records": records})
