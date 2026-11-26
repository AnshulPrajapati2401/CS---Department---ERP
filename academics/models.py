"""CS Department academic structure: sessions, programs, semesters, subjects."""

from django.db import models
from django.db.models import F, Q

from core.models import SoftDeleteModel, TimeStampedModel


class AcademicSession(TimeStampedModel):
    """Academic year / term (e.g., 2026-2027)."""

    name = models.CharField(max_length=50, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gt=F("start_date")),
                name="session_end_after_start",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Program(SoftDeleteModel):
    """CS Department degree / track (e.g., B.Tech CS, M.Tech CS, B.Sc CS)."""

    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    duration_years = models.PositiveSmallIntegerField(default=4)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Semester(TimeStampedModel):
    """Semester within a CS program (e.g., Semester 1..8)."""

    program = models.ForeignKey(
        Program,
        on_delete=models.PROTECT,
        related_name="semesters",
    )
    number = models.PositiveSmallIntegerField()
    name = models.CharField(max_length=50)

    class Meta:
        ordering = ["program", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["program", "number"],
                name="unique_program_semester",
            ),
            models.CheckConstraint(
                condition=Q(number__gte=1) & Q(number__lte=12),
                name="valid_semester_number",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.program.code} - {self.name}"


class Subject(SoftDeleteModel):
    """CS Department subject assigned to a semester and a teacher."""

    class SubjectType(models.TextChoices):
        CORE = "CORE", "Core"
        ELECTIVE = "ELECTIVE", "Elective"
        LAB = "LAB", "Practical / Lab"

    code = models.CharField(max_length=24, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    semester = models.ForeignKey(
        Semester,
        on_delete=models.PROTECT,
        related_name="subjects",
    )
    teacher = models.ForeignKey(
        "accounts.TeacherProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subjects",
    )
    credits = models.PositiveSmallIntegerField(default=4)
    subject_type = models.CharField(
        max_length=10,
        choices=SubjectType.choices,
        default=SubjectType.CORE,
    )

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"
