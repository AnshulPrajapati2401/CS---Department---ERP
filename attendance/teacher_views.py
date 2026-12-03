"""Teacher attendance views with strict RBAC and subject ownership checks."""

import json
from datetime import date

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from academics.models import AcademicSession, Subject
from accounts.models import StudentProfile
from accounts.permissions import teacher_required
from attendance.models import Attendance, AttendanceRecord


@teacher_required
def teacher_subjects(request):
    teacher = request.user.teacher_profile
    subjects = list(
        Subject.objects.filter(teacher=teacher, is_active=True).values(
            "id", "code", "name", "semester_id", "credits", "subject_type"
        )
    )
    return JsonResponse({"subjects": subjects})


@teacher_required
def get_subject_students(request, subject_id: int):
    teacher = request.user.teacher_profile
    subject = Subject.objects.filter(id=subject_id, teacher=teacher, is_active=True).first()
    if not subject:
        return JsonResponse({"error": "Subject not found or not assigned to you."}, status=404)
    students = list(
        StudentProfile.objects.select_related("user")
        .filter(current_semester=subject.semester, user__is_active=True)
        .values("id", "roll_number", "division", "user__first_name", "user__last_name")
    )
    return JsonResponse({"subject_id": subject.id, "students": students})


@teacher_required
@require_POST
@transaction.atomic
def save_attendance(request):
    teacher = request.user.teacher_profile
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    subject = get_object_or_404(
        Subject, id=payload.get("subject_id"), teacher=teacher, is_active=True
    )
    session = get_object_or_404(AcademicSession, id=payload.get("session_id"))

    try:
        att_date = date.fromisoformat(str(payload.get("date", "")))
    except ValueError:
        return JsonResponse({"error": "Invalid date format (expected YYYY-MM-DD)."}, status=400)

    records = payload.get("records")
    if not isinstance(records, list) or not records:
        return JsonResponse({"error": "Attendance records list is required."}, status=400)

    valid_statuses = {choice for choice, _ in AttendanceRecord.Status.choices}
    attendance, _ = Attendance.objects.update_or_create(
        session=session,
        subject=subject,
        date=att_date,
        defaults={"taken_by": teacher},
    )

    for item in records:
        student_id = item.get("student_id")
        status_val = str(item.get("status", "")).upper()
        if status_val not in valid_statuses:
            transaction.set_rollback(True)
            return JsonResponse({"error": f"Invalid status: {status_val}"}, status=400)

        student = StudentProfile.objects.filter(
            id=student_id, current_semester=subject.semester, user__is_active=True
        ).first()
        if not student:
            transaction.set_rollback(True)
            return JsonResponse({"error": f"Invalid student {student_id} for this subject."}, status=400)

        AttendanceRecord.objects.update_or_create(
            attendance=attendance,
            student=student,
            defaults={"status": status_val, "remarks": str(item.get("remarks", ""))[:255]},
        )

    return JsonResponse({"attendance_id": attendance.id, "saved_count": len(records)}, status=201)


@teacher_required
def get_attendance_records(request, attendance_id: int):
    teacher = request.user.teacher_profile
    attendance = get_object_or_404(Attendance, id=attendance_id, subject__teacher=teacher)
    records = list(
        attendance.records.select_related("student", "student__user").values(
            "student_id", "student__roll_number", "status", "remarks"
        )
    )
    return JsonResponse({"attendance_id": attendance.id, "date": str(attendance.date), "records": records})
