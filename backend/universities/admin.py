# backend/universities/admin.py
from django.contrib import admin
from .models import University

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "state_province", "website", "created_at")
    list_filter = ("country", "state_province")
    search_fields = ("name", "country", "state_province")
# gati123