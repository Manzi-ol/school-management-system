from datetime import date

from django.core.exceptions import ValidationError
from django.db import models


class Teacher(models.Model):
    name = models.CharField(max_length=80)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    subject = models.CharField(max_length=60)

    def __str__(self):
        return self.name


class Classroom(models.Model):
    name = models.CharField(max_length=40, unique=True)
    level = models.CharField(max_length=30)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True, related_name="classes")

    def __str__(self):
        return self.name


class Student(models.Model):
    name = models.CharField(max_length=80)
    admission_no = models.CharField(max_length=20, unique=True)
    classroom = models.ForeignKey(Classroom, on_delete=models.PROTECT, related_name="students")
    guardian = models.CharField(max_length=80, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return "%s (%s)" % (self.name, self.admission_no)


class Attendance(models.Model):
    STATUS = [("present", "Present"), ("absent", "Absent"), ("late", "Late")]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attendance")
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS, default="present")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "date"], name="unique_attendance_day")]

    def clean(self):
        if self.status not in dict(self.STATUS):
            raise ValidationError("Invalid attendance status.")
        if self.date and self.date > date.today():
            raise ValidationError("Attendance cannot be recorded for a future date.")


class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="grades")
    subject = models.CharField(max_length=60)
    score = models.DecimalField(max_digits=5, decimal_places=1)
    term = models.CharField(max_length=20, default="Term 1")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "subject", "term"], name="unique_grade_term")]

    def clean(self):
        if self.score is not None and not (0 <= float(self.score) <= 100):
            raise ValidationError("Score must be between 0 and 100.")

    @property
    def letter(self):
        score = float(self.score)
        return "A" if score >= 80 else "B" if score >= 70 else "C" if score >= 60 else "D" if score >= 50 else "F"