"""Attendance tracking models for CS Department subjects."""

from django.db import models

from core.models import TimeStampedModel


class Attendance(TimeStampedModel):
    """A single class attendance session for a subject and date."""

    session = models.ForeignKey(
        "academics.AcademicSession",
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )
    subject = models.ForeignKey(
        "academics.Subject",
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )
    taken_by = models.ForeignKey(
        "accounts.TeacherProfile",
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )
    date = models.DateField(db_index=True)

    class Meta:
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "subject", "date"],
                name="unique_attendance_per_subject_date",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.subject.code} - {self.date}"


class AttendanceRecord(TimeStampedModel):
    """Per-student attendance status within an Attendance session."""

    class Status(models.TextChoices):
        PRESENT = "PRESENT", "Present"
        ABSENT = "ABSENT", "Absent"
        LATE = "LATE", "Late"
        EXCUSED = "EXCUSED", "Excused"

    attendance = models.ForeignKey(
        Attendance,
        on_delete=models.CASCADE,
        related_name="records",
    )
    student = models.ForeignKey(
        "accounts.StudentProfile",
        on_delete=models.PROTECT,
        related_name="attendance_records",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ABSENT,
    )
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attendance", "student"],
                name="unique_student_attendance_record",
            ),
        ]
        indexes = [
            models.Index(fields=["student", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.student.roll_number} - {self.attendance.date}: {self.status}"
