"""Identity, authentication, and role-separated profile models."""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import FileExtensionValidator
from django.db import models

from core.models import TimeStampedModel


class CustomUserManager(BaseUserManager):
    """Email-based user manager without username."""

    def _create_user(self, email: str, password: str | None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", CustomUser.Role.ADMIN)
        if not extra_fields.get("is_staff") or not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_staff=True and is_superuser=True.")
        return self._create_user(email, password, **extra_fields)


class CustomUser(AbstractUser, TimeStampedModel):
    """Unified authentication model for CS Department roles."""

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "HOD / Admin"
        TEACHER = "TEACHER", "Teacher"
        STUDENT = "STUDENT", "Student"

    class Gender(models.TextChoices):
        MALE = "M", "Male"
        FEMALE = "F", "Female"
        OTHER = "O", "Other"

    username = None
    email = models.EmailField(unique=True, db_index=True)
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
        db_index=True,
    )
    gender = models.CharField(max_length=1, choices=Gender.choices, blank=True)
    profile_pic = models.ImageField(
        upload_to="profiles/",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "webp"])],
    )
    address = models.TextField(blank=True)
    fcm_token = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = CustomUserManager()

    class Meta:
        indexes = [
            models.Index(fields=["role", "is_active"]),
        ]

    def __str__(self) -> str:
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.email


class AdminProfile(TimeStampedModel):
    """CS Department HOD / Administrator profile."""

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="admin_profile",
    )
    employee_id = models.CharField(max_length=32, unique=True)
    designation = models.CharField(max_length=100, default="Head of Department (CS)")

    def __str__(self) -> str:
        return f"{self.user} ({self.employee_id})"


class TeacherProfile(TimeStampedModel):
    """CS Department faculty / teacher profile."""

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="teacher_profile",
    )
    employee_id = models.CharField(max_length=32, unique=True, db_index=True)
    designation = models.CharField(max_length=100, default="Assistant Professor")
    specialization = models.CharField(max_length=150, blank=True)
    joining_date = models.DateField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.user} ({self.employee_id})"


class StudentProfile(TimeStampedModel):
    """CS Department student profile."""

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )
    roll_number = models.CharField(max_length=32, unique=True, db_index=True)
    program = models.ForeignKey(
        "academics.Program",
        on_delete=models.PROTECT,
        related_name="students",
    )
    current_semester = models.ForeignKey(
        "academics.Semester",
        on_delete=models.PROTECT,
        related_name="students",
    )
    session = models.ForeignKey(
        "academics.AcademicSession",
        on_delete=models.PROTECT,
        related_name="students",
    )
    division = models.CharField(max_length=10, default="A")
    admission_year = models.PositiveSmallIntegerField()

    class Meta:
        indexes = [
            models.Index(fields=["program", "current_semester", "division"]),
        ]

    def __str__(self) -> str:
        return f"{self.roll_number} - {self.user}"
