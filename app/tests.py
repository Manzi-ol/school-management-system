from datetime import date, timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Attendance, Classroom, Grade, Student, Teacher


class SchoolTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.teacher = Teacher.objects.create(name="Aline Uwase", email="aline@example.rw", phone="0788000001", subject="Mathematics")
        cls.room = Classroom.objects.create(name="S1 A", level="Senior 1", teacher=cls.teacher)
        cls.student = Student.objects.create(name="Eric Niyonzima", admission_no="ADM-001", classroom=cls.room, guardian="Jean")

    def test_public_pages_render(self):
        for url in ["/", "/students/", "/students/%s/" % self.student.pk, "/teachers/", "/classes/", "/attendance/", "/grades/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_create_student(self):
        response = self.client.post("/students/new/", {"name": "Diane Mukamana", "admission_no": "ADM-002",
                                                       "classroom": self.room.pk, "guardian": "Claudine", "phone": "0788000002"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Student.objects.count(), 2)

    def test_duplicate_admission_rejected(self):
        response = self.client.post("/students/new/", {"name": "Copy", "admission_no": "ADM-001", "classroom": self.room.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Student.objects.count(), 1)
        self.assertContains(response, "already exists")

    def test_grade_score_validation(self):
        response = self.client.post("/grades/new/", {"student": self.student.pk, "subject": "Physics",
                                                     "score": "150", "term": "Term 1"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Grade.objects.count(), 0)
        self.assertContains(response, "between 0 and 100")

    def test_letter_grades(self):
        for score, letter in [(85, "A"), (72, "B"), (61, "C"), (55, "D"), (40, "F")]:
            self.assertEqual(Grade(student=self.student, subject="Math", score=score, term=str(score)).letter, letter)

    def test_attendance_saves_and_updates(self):
        payload = {"classroom": self.room.pk, "date": date.today().isoformat(), "save": "1",
                   "status_%s" % self.student.pk: "late"}
        self.client.post("/attendance/", payload)
        self.assertEqual(Attendance.objects.get().status, "late")
        payload["status_%s" % self.student.pk] = "absent"
        self.client.post("/attendance/", payload)
        self.assertEqual(Attendance.objects.count(), 1)
        self.assertEqual(Attendance.objects.get().status, "absent")

    def test_future_attendance_rejected(self):
        future = (date.today() + timedelta(days=2)).isoformat()
        self.client.post("/attendance/", {"classroom": self.room.pk, "date": future, "save": "1",
                                          "status_%s" % self.student.pk: "present"})
        self.assertEqual(Attendance.objects.count(), 0)

    def test_student_profile_shows_average(self):
        Grade.objects.create(student=self.student, subject="Math", score=80, term="Term 1")
        Grade.objects.create(student=self.student, subject="English", score=60, term="Term 1")
        self.assertContains(self.client.get("/students/%s/" % self.student.pk), "70.0")

    def test_seed_command_is_idempotent(self):
        out = StringIO()
        call_command("seed", stdout=out)
        first = Student.objects.count()
        call_command("seed", stdout=out)
        self.assertEqual(Student.objects.count(), first)
        self.assertGreaterEqual(first, 12)