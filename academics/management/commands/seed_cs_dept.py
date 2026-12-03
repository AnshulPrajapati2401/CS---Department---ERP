"""Seed initial CS Department programs, semesters, and academic session."""

from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from academics.models import AcademicSession, Program, Semester


class Command(BaseCommand):
    help = "Seeds initial CS Department programs, semesters, and current academic session."

    @transaction.atomic
    def handle(self, *args, **options):
        session, created = AcademicSession.objects.get_or_create(
            name="2026-2027",
            defaults={
                "start_date": date(2026, 7, 1),
                "end_date": date(2027, 5, 31),
                "is_current": True,
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created session: {session.name}"))

        programs = [
            ("BTECH-CS", "B.Tech Computer Science", 4, 8),
            ("MTECH-CS", "M.Tech Computer Science", 2, 4),
        ]
        for code, name, years, num_sems in programs:
            program, p_created = Program.objects.get_or_create(
                code=code,
                defaults={"name": name, "duration_years": years},
            )
            if p_created:
                self.stdout.write(self.style.SUCCESS(f"Created program: {program}"))
            for sem_num in range(1, num_sems + 1):
                Semester.objects.get_or_create(
                    program=program,
                    number=sem_num,
                    defaults={"name": f"Semester {sem_num}"},
                )

        self.stdout.write(self.style.SUCCESS("CS Department seed data complete."))
