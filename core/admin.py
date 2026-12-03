from django.contrib import admin

from .models import Intervention, InterventionRecord, Quiz, Score, Student

admin.site.register([Student, Quiz, Score, Intervention, InterventionRecord])
