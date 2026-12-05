from django.contrib import admin

from .models import Attendance, Classroom, Grade, Student, Teacher

admin.site.register([Teacher, Classroom, Student, Attendance, Grade])