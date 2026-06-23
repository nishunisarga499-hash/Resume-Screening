from django.contrib import admin

from .models import CandidateProfile, Resume


class ResumeInline(admin.TabularInline):
    model = Resume
    extra = 0
    readonly_fields = ['parsed_name', 'parsed_email', 'is_processed', 'uploaded_at']


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'experience', 'ats_score', 'created_at']
    search_fields = ['full_name', 'email', 'user__username']
    filter_horizontal = ['skills']
    inlines = [ResumeInline]


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'version', 'is_active', 'is_processed', 'uploaded_at']
    list_filter = ['is_active', 'is_processed']
    search_fields = ['candidate__full_name', 'parsed_name']
