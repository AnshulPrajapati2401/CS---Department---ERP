"""Leave, feedback, and notification views with strict user-scoped ownership."""

from datetime import date

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from accounts.models import CustomUser
from accounts.permissions import role_required
from leave_feedback.models import Feedback, LeaveRequest, Notification


@role_required(CustomUser.Role.TEACHER, CustomUser.Role.STUDENT)
def my_leaves(request):
    leaves = list(
        LeaveRequest.objects.filter(applicant=request.user).values(
            "id", "leave_type", "start_date", "end_date", "reason", "status", "review_note"
        )
    )
    return JsonResponse({"leaves": leaves})


@role_required(CustomUser.Role.TEACHER, CustomUser.Role.STUDENT)
@require_POST
def apply_leave(request):
    leave_type = request.POST.get("leave_type", LeaveRequest.LeaveType.CASUAL).upper()
    if leave_type not in {c for c, _ in LeaveRequest.LeaveType.choices}:
        return JsonResponse({"error": "Invalid leave type."}, status=400)
    try:
        start_date = date.fromisoformat(request.POST.get("start_date", ""))
        end_date = date.fromisoformat(request.POST.get("end_date", ""))
    except ValueError:
        return JsonResponse({"error": "Invalid date format (YYYY-MM-DD)."}, status=400)
    if end_date < start_date:
        return JsonResponse({"error": "end_date cannot be before start_date."}, status=400)
    reason = request.POST.get("reason", "").strip()
    if not reason:
        return JsonResponse({"error": "Reason is required."}, status=400)

    leave = LeaveRequest.objects.create(
        applicant=request.user,
        leave_type=leave_type,
        start_date=start_date,
        end_date=end_date,
        reason=reason,
    )
    return JsonResponse({"id": leave.id, "status": leave.status}, status=201)


@role_required(CustomUser.Role.TEACHER, CustomUser.Role.STUDENT)
def my_feedback(request):
    feedbacks = list(
        Feedback.objects.filter(sender=request.user).values(
            "id", "subject_line", "message", "reply", "created_at"
        )
    )
    return JsonResponse({"feedbacks": feedbacks})


@role_required(CustomUser.Role.TEACHER, CustomUser.Role.STUDENT)
@require_POST
def submit_feedback(request):
    message = request.POST.get("message", "").strip()
    if not message:
        return JsonResponse({"error": "Feedback message is required."}, status=400)
    fb = Feedback.objects.create(
        sender=request.user,
        subject_line=request.POST.get("subject_line", "")[:150],
        message=message,
    )
    return JsonResponse({"id": fb.id}, status=201)


@login_required
def my_notifications(request):
    notifications = list(
        Notification.objects.filter(recipient=request.user).values(
            "id", "title", "message", "is_read", "created_at"
        )
    )
    return JsonResponse({"notifications": notifications})


@login_required
@require_POST
def mark_notification_read(request, notification_id: int):
    notification = Notification.objects.filter(id=notification_id, recipient=request.user).first()
    if not notification:
        return JsonResponse({"error": "Notification not found."}, status=404)
    notification.is_read = True
    notification.save(update_fields=["is_read", "updated_at"])
    return JsonResponse({"id": notification.id, "is_read": True})
