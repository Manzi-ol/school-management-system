from datetime import date

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from .models import Attendance, Classroom, Grade, Student, Teacher


def opts(items, selected=None):
    return [{"value": str(i.pk), "label": str(i), "selected": str(i.pk) == str(selected or "")} for i in items]


def form_page(request, title, fields, save, cancel):
    if request.method == "POST":
        data = {f["name"]: request.POST.get(f["name"], "").strip() for f in fields}
        try:
            messages.success(request, "Saved successfully.")
            return redirect(save(data))
        except (ValidationError, ValueError, IntegrityError) as exc:
            if hasattr(exc, "messages"):
                message = exc.messages[0]
            elif "UNIQUE constraint failed" in str(exc):
                message = "That record already exists."
            else:
                message = str(exc) or "Please check the form."
            messages.error(request, message)
            for field in fields:
                if field["name"] in data:
                    field["value"] = data[field["name"]]
    return render(request, "form.html", {"title": title, "fields": fields, "cancel": cancel})


def table(request, title, columns, rows, add_url=None, subtitle=""):
    return render(request, "list.html", {"title": title, "columns": columns, "rows": rows,
                                         "add_url": add_url, "subtitle": subtitle})


def home(request):
    today = date.today()
    total = Student.objects.count()
    present = Attendance.objects.filter(date=today, status="present").count()
    return render(request, "index.html", {
        "students": total, "teachers": Teacher.objects.count(), "classes": Classroom.objects.count(),
        "present": present, "attendance_pct": round(present * 100 / total) if total else 0,
        "recent": Student.objects.select_related("classroom").order_by("-id")[:5], "today": today,
    })


def students(request):
    rows = [{"cells": [s.admission_no, s.name, s.classroom.name, s.guardian or "-"],
             "actions": [{"label": "Profile", "url": "/students/%s/" % s.pk}]}
            for s in Student.objects.select_related("classroom").order_by("name")]
    return table(request, "Students", ["Admission", "Name", "Class", "Guardian"], rows, "/students/new/",
                 "Every learner enrolled this term.")


def student_new(request):
    fields = [
        {"name": "name", "label": "Full name", "required": True},
        {"name": "admission_no", "label": "Admission number", "required": True},
        {"name": "classroom", "label": "Class", "type": "select", "options": opts(Classroom.objects.all())},
        {"name": "guardian", "label": "Guardian name"},
        {"name": "phone", "label": "Guardian phone"},
    ]

    def save(data):
        student = Student(name=data["name"], admission_no=data["admission_no"],
                          classroom_id=data["classroom"] or None, guardian=data["guardian"], phone=data["phone"])
        student.full_clean()
        student.save()
        return "/students/%s/" % student.pk
    return form_page(request, "New student", fields, save, "/students/")


def student_detail(request, pk):
    student = get_object_or_404(Student.objects.select_related("classroom"), pk=pk)
    grades = student.grades.order_by("subject")
    average = round(sum(float(g.score) for g in grades) / len(grades), 1) if grades else 0
    return render(request, "student_detail.html", {
        "student": student, "grades": grades, "average": average,
        "attendance": student.attendance.order_by("-date")[:10],
        "present": student.attendance.filter(status="present").count(),
        "records": student.attendance.count(),
    })


def teachers(request):
    rows = [{"cells": [t.name, t.subject, t.email, t.phone]} for t in Teacher.objects.order_by("name")]
    return table(request, "Teachers", ["Name", "Subject", "Email", "Phone"], rows, "/teachers/new/",
                 "Teaching staff and their subjects.")


def teacher_new(request):
    fields = [
        {"name": "name", "label": "Full name", "required": True},
        {"name": "email", "label": "Email", "type": "email", "required": True},
        {"name": "phone", "label": "Phone"},
        {"name": "subject", "label": "Main subject", "required": True},
    ]

    def save(data):
        teacher = Teacher(**data)
        teacher.full_clean()
        teacher.save()
        return "/teachers/"
    return form_page(request, "New teacher", fields, save, "/teachers/")


def classes(request):
    rows = [{"cells": [r.name, r.level, r.teacher.name if r.teacher else "-", r.students.count()]}
            for r in Classroom.objects.select_related("teacher")]
    return table(request, "Classes", ["Class", "Level", "Class teacher", "Students"], rows, "/classes/new/",
                 "Classrooms and their current enrolment.")


def class_new(request):
    fields = [
        {"name": "name", "label": "Class name", "required": True},
        {"name": "level", "label": "Level", "required": True},
        {"name": "teacher", "label": "Class teacher", "type": "select",
         "options": [{"value": "", "label": "Not assigned", "selected": True}] + opts(Teacher.objects.all())},
    ]

    def save(data):
        room = Classroom(name=data["name"], level=data["level"], teacher_id=data["teacher"] or None)
        room.full_clean()
        room.save()
        return "/classes/"
    return form_page(request, "New class", fields, save, "/classes/")


def attendance(request):
    rooms = list(Classroom.objects.order_by("name"))
    class_id = request.POST.get("classroom") or request.GET.get("classroom") or (str(rooms[0].pk) if rooms else "")
    day = request.POST.get("date") or request.GET.get("date") or date.today().isoformat()
    try:
        date.fromisoformat(day)
    except ValueError:
        day = date.today().isoformat()
    students = list(Student.objects.filter(classroom_id=class_id).order_by("name")) if class_id else []
    if request.method == "POST" and request.POST.get("save"):
        if date.fromisoformat(day) > date.today():
            messages.error(request, "Attendance cannot be recorded for a future date.")
        else:
            for student in students:
                status = request.POST.get("status_%s" % student.pk, "present")
                if status in dict(Attendance.STATUS):
                    Attendance.objects.update_or_create(student=student, date=day, defaults={"status": status})
            messages.success(request, "Attendance saved for %s." % day)
        return redirect("/attendance/?classroom=%s&date=%s" % (class_id, day))
    recorded = {a.student_id: a.status for a in Attendance.objects.filter(student__in=students, date=day)}
    return render(request, "attendance.html", {
        "rooms": rooms, "class_id": str(class_id), "day": day,
        "rows": [{"student": s, "status": recorded.get(s.pk, "present")} for s in students],
        "statuses": Attendance.STATUS,
    })


def grades(request):
    rows = [{"cells": [g.student.name, g.student.classroom.name, g.subject, g.score, g.letter, g.term]}
            for g in Grade.objects.select_related("student", "student__classroom").order_by("student__name", "subject")]
    return table(request, "Grades", ["Student", "Class", "Subject", "Score", "Grade", "Term"], rows,
                 "/grades/new/", "Scores are marked out of 100.")


def grade_new(request):
    fields = [
        {"name": "student", "label": "Student", "type": "select",
         "options": opts(Student.objects.select_related("classroom").order_by("name"))},
        {"name": "subject", "label": "Subject", "required": True},
        {"name": "score", "label": "Score (0-100)", "type": "number", "step": "0.1", "required": True},
        {"name": "term", "label": "Term", "value": "Term 1", "required": True},
    ]

    def save(data):
        grade = Grade(student_id=data["student"] or None, subject=data["subject"],
                      score=float(data["score"]), term=data["term"])
        grade.full_clean()
        grade.save()
        return "/grades/"
    return form_page(request, "Record grade", fields, save, "/grades/")