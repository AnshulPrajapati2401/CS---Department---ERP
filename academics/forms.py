"""Forms for CS Department Admin (HOD) management."""

from django import forms
from django.db import transaction

from academics.models import AcademicSession, Program, Semester, Subject
from accounts.models import CustomUser, StudentProfile, TeacherProfile


class AcademicSessionForm(forms.ModelForm):
    class Meta:
        model = AcademicSession
        fields = ["name", "start_date", "end_date", "is_current"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ["code", "name", "duration_years"]


class SemesterForm(forms.ModelForm):
    class Meta:
        model = Semester
        fields = ["program", "number", "name"]


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["code", "name", "semester", "teacher", "credits", "subject_type"]


class TeacherCreateForm(forms.Form):
    email = forms.EmailField()
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput, min_length=8)
    employee_id = forms.CharField(max_length=32)
    designation = forms.CharField(max_length=100, initial="Assistant Professor")
    specialization = forms.CharField(max_length=150, required=False)

    def clean_email(self) -> str:
        email = self.cleaned_data["email"].strip().lower()
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean_employee_id(self) -> str:
        emp_id = self.cleaned_data["employee_id"].strip()
        if TeacherProfile.objects.filter(employee_id=emp_id).exists():
            raise forms.ValidationError("A teacher with this employee ID already exists.")
        return emp_id

    @transaction.atomic
    def save(self) -> TeacherProfile:
        user = CustomUser.objects.create_user(
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
            role=CustomUser.Role.TEACHER,
        )
        return TeacherProfile.objects.create(
            user=user,
            employee_id=self.cleaned_data["employee_id"],
            designation=self.cleaned_data["designation"],
            specialization=self.cleaned_data.get("specialization", ""),
        )


class StudentCreateForm(forms.Form):
    email = forms.EmailField()
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput, min_length=8)
    roll_number = forms.CharField(max_length=32)
    program = forms.ModelChoiceField(queryset=Program.objects.filter(is_active=True))
    current_semester = forms.ModelChoiceField(queryset=Semester.objects.all())
    session = forms.ModelChoiceField(queryset=AcademicSession.objects.all())
    division = forms.CharField(max_length=10, initial="A")
    admission_year = forms.IntegerField(min_value=2000, max_value=2100)

    def clean_email(self) -> str:
        email = self.cleaned_data["email"].strip().lower()
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean_roll_number(self) -> str:
        roll = self.cleaned_data["roll_number"].strip()
        if StudentProfile.objects.filter(roll_number=roll).exists():
            raise forms.ValidationError("A student with this roll number already exists.")
        return roll

    @transaction.atomic
    def save(self) -> StudentProfile:
        user = CustomUser.objects.create_user(
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
            role=CustomUser.Role.STUDENT,
        )
        return StudentProfile.objects.create(
            user=user,
            roll_number=self.cleaned_data["roll_number"],
            program=self.cleaned_data["program"],
            current_semester=self.cleaned_data["current_semester"],
            session=self.cleaned_data["session"],
            division=self.cleaned_data["division"],
            admission_year=self.cleaned_data["admission_year"],
        )
