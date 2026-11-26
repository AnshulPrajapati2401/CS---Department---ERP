"""Extensible assessment and student result models."""

from django.db import models
from django.db.models import Q

from core.models import TimeStampedModel


class Assessment(TimeStampedModel):
    """Extensible evaluation definition (internal, lab, midterm, final, etc.)."""

    class AssessmentType(models.TextChoices):
        INTERNAL = "INTERNAL", "Internal Test"
        MIDTERM = "MIDTERM", "Midterm Exam"
        LAB = "LAB", "Lab / Practical"
        ASSIGNMENT = "ASSIGNMENT", "Assignment"
        FINAL = "FINAL", "Final Exam"

    subject = models.ForeignKey(
        "academics.Subject",
        on_delete=models.PROTECT,
        related_name="assessments",
    )
    session = models.ForeignKey(
        "academics.AcademicSession",
        on_delete=models.PROTECT,
        related_name="assessments",
    )
    title = models.CharField(max_length=100)
    assessment_type = models.CharField(
        max_length=15,
        choices=AssessmentType.choices,
        default=AssessmentType.INTERNAL,
    )
    max_marks = models.DecimalField(max_digits=6, decimal_places=2)
    conducted_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "session", "title"],
                name="unique_assessment_per_subject_session",
            ),
            models.CheckConstraint(
                condition=Q(max_marks__gt=0),
                name="positive_max_marks",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.subject.code} - {self.title} ({self.max_marks})"


class StudentResult(TimeStampedModel):
    """Score achieved by a student in a specific Assessment."""

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="results",
    )
    student = models.ForeignKey(
        "accounts.StudentProfile",
        on_delete=models.PROTECT,
        related_name="results",
    )
    marks_obtained = models.DecimalField(max_digits=6, decimal_places=2)
    entered_by = models.ForeignKey(
        "accounts.TeacherProfile",
        on_delete=models.SET_NULL,
        null=True,
        related_name="entered_results",
    )
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "student"],
                name="unique_result_per_assessment_student",
            ),
            models.CheckConstraint(
                condition=Q(marks_obtained__gte=0),
                name="non_negative_marks_obtained",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.student.roll_number} - {self.assessment}: {self.marks_obtained}"
