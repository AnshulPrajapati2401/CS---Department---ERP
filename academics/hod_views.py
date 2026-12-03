"""CS Department Admin (HOD) views with strict RBAC and POST-only mutations."""

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from academics.forms import (
    AcademicSessionForm,
    ProgramForm,
    StudentCreateForm,
    SubjectForm,
    TeacherCreateForm,
)
from academics.models import AcademicSession, Program, Subject
from accounts.models import StudentProfile, TeacherProfile
from accounts.permissions import admin_required
from leave_feedback.models import Feedback, LeaveRequest


@admin_required
def hod_dashboard(request):
    data = {
        "total_students": StudentProfile.objects.filter(user__is_active=True).count(),
        "total_teachers": TeacherProfile.objects.filter(user__is_active=True).count(),
        "total_programs": Program.objects.filter(is_active=True).count(),
        "total_subjects": Subject.objects.filter(is_active=True).count(),
        "pending_leaves": LeaveRequest.objects.filter(status=LeaveRequest.Status.PENDING).count(),
    }
    return JsonResponse(data)


@admin_required
def manage_sessions(request):
    sessions = list(AcademicSession.objects.values("id", "name", "start_date", "end_date", "is_current"))
    return JsonResponse({"sessions": sessions})


@admin_required
@require_POST
def add_session(request):
    form = AcademicSessionForm(request.POST)
    if form.is_valid():
        session = form.save()
        return JsonResponse({"id": session.id, "name": session.name}, status=201)
    return JsonResponse({"errors": form.errors}, status=400)


@admin_required
def manage_programs(request):
    programs = list(Program.objects.filter(is_active=True).values("id", "code", "name", "duration_years"))
    return JsonResponse({"programs": programs})


@admin_required
@require_POST
def add_program(request):
    form = ProgramForm(request.POST)
    if form.is_valid():
        program = form.save()
        return JsonResponse({"id": program.id, "code": program.code}, status=201)
    return JsonResponse({"errors": form.errors}, status=400)


@admin_required
@require_POST
def deactivate_program(request, program_id: int):
    program = get_object_or_404(Program, id=program_id, is_active=True)
    program.soft_delete()
    return JsonResponse({"status": "deactivated", "id": program.id})


@admin_required
def manage_subjects(request):
    subjects = list(
        Subject.objects.filter(is_active=True).values("id", "code", "name", "semester_id", "teacher_id", "credits")
    )
    return JsonResponse({"subjects": subjects})


@admin_required
@require_POST
def add_subject(request):
    form = SubjectForm(request.POST)
    if form.is_valid():
        subject = form.save()
        return JsonResponse({"id": subject.id, "code": subject.code}, status=201)
    return JsonResponse({"errors": form.errors}, status=400)


@admin_required
@require_POST
def deactivate_subject(request, subject_id: int):
    subject = get_object_or_404(Subject, id=subject_id, is_active=True)
    subject.soft_delete()
    return JsonResponse({"status": "deactivated", "id": subject.id})


@admin_required
def manage_teachers(request):
    teachers = list(
        TeacherProfile.objects.select_related("user")
        .filter(user__is_active=True)
        .values("id", "employee_id", "designation", "user__email", "user__first_name", "user__last_name")
    )
    return JsonResponse({"teachers": teachers})


@admin_required
@require_POST
def add_teacher(request):
    form = TeacherCreateForm(request.POST)
    if form.is_valid():
        teacher = form.save()
        return JsonResponse({"id": teacher.id, "employee_id": teacher.employee_id}, status=201)
    return JsonResponse({"errors": form.errors}, status=400)


@admin_required
def manage_students(request):
    students = list(
        StudentProfile.objects.select_related("user", "program", "current_semester")
        .filter(user__is_active=True)
        .values("id", "roll_number", "division", "program__code", "user__email", "user__first_name", "user__last_name")
    )
    return JsonResponse({"students": students})


@admin_required
@require_POST
def add_student(request):
    form = StudentCreateForm(request.POST)
    if form.is_valid():
        student = form.save()
        return JsonResponse({"id": student.id, "roll_number": student.roll_number}, status=201)
    return JsonResponse({"errors": form.errors}, status=400)


@admin_required
@require_POST
def review_leave(request, leave_id: int):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    decision = request.POST.get("status", "").upper()
    if decision not in (LeaveRequest.Status.APPROVED, LeaveRequest.Status.REJECTED):
        return JsonResponse({"error": "Invalid status."}, status=400)
    leave.status = decision
    leave.reviewed_by = request.user
    leave.reviewed_at = timezone.now()
    leave.review_note = request.POST.get("review_note", "")
    leave.save(update_fields=["status", "reviewed_by", "reviewed_at", "review_note", "updated_at"])
    return JsonResponse({"id": leave.id, "status": leave.status})


@admin_required
@require_POST
def reply_feedback(request, feedback_id: int):
    feedback = get_object_or_404(Feedback, id=feedback_id)
    reply_text = request.POST.get("reply", "").strip()
    if not reply_text:
        return JsonResponse({"error": "Reply cannot be empty."}, status=400)
    feedback.reply = reply_text
    feedback.replied_by = request.user
    feedback.replied_at = timezone.now()
    feedback.save(update_fields=["reply", "replied_by", "replied_at", "updated_at"])
    return JsonResponse({"id": feedback.id, "reply": feedback.reply})
