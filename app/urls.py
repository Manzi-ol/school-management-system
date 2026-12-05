from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("students/", views.students, name="students"),
    path("students/new/", views.student_new, name="student_new"),
    path("students/<int:pk>/", views.student_detail, name="student_detail"),
    path("teachers/", views.teachers, name="teachers"),
    path("teachers/new/", views.teacher_new, name="teacher_new"),
    path("classes/", views.classes, name="classes"),
    path("classes/new/", views.class_new, name="class_new"),
    path("attendance/", views.attendance, name="attendance"),
    path("grades/", views.grades, name="grades"),
    path("grades/new/", views.grade_new, name="grade_new"),
]