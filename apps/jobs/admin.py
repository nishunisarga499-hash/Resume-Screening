from django.contrib import admin

from .models import Job, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'recruiter', 'location', 'experience_required', 'is_active', 'created_at']
    list_filter = ['is_active', 'company']
    search_fields = ['title', 'description', 'location']
    filter_horizontal = ['required_skills']
