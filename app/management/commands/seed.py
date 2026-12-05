from datetime import date

from django.core.management.base import BaseCommand

from app.models import Attendance, Classroom, Grade, Student, Teacher


class Command(BaseCommand):
    help = "Create demo school data."

    def handle(self, *args, **options):
        teacher, _ = Teacher.objects.get_or_create(
            email="aline.uwase@example.rw",
            defaults={"name": "Aline Uwase", "phone": "0788000001", "subject": "Mathematics"})
        rooms = []
        for name, level in [("S1 A", "Senior 1"), ("S2 A", "Senior 2"), ("S3 A", "Senior 3")]:
            room, _ = Classroom.objects.get_or_create(name=name, defaults={"level": level, "teacher": teacher})
            rooms.append(room)
        names = ["Eric Niyonzima", "Diane Mukamana", "Jean Bosco", "Claudine Uwera", "Patrick Habimana",
                 "Alice Ingabire", "Samuel Mugisha", "Grace Umutoni", "Olivier Ndayisaba", "Chantal Nyirahabimana",
                 "Emmanuel Kwizera", "Sandrine Uwase"]
        for index, name in enumerate(names):
            Student.objects.get_or_create(admission_no="ADM-%03d" % (index + 1), defaults={
                "name": name, "classroom": rooms[index % len(rooms)],
                "guardian": "Guardian %d" % (index + 1), "phone": "07881000%02d" % (index + 1)})
        for student in Student.objects.all():
            Attendance.objects.get_or_create(student=student, date=date.today(),
                                             defaults={"status": "absent" if student.pk % 5 == 0 else "present"})
            for subject, score in [("Mathematics", 70 + student.pk % 25), ("English", 62 + student.pk % 30),
                                   ("Physics", 58 + student.pk % 35)]:
                Grade.objects.get_or_create(student=student, subject=subject, term="Term 1",
                                            defaults={"score": min(score, 100)})
        self.stdout.write("Seeded %d students across %d classes." % (Student.objects.count(), Classroom.objects.count()))