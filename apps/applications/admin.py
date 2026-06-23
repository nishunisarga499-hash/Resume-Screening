from django.contrib import admin

from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'job', 'match_score', 'rank', 'status', 'created_at']
    list_filter = ['status', 'job__company']
    search_fields = ['candidate__full_name', 'job__title']
    readonly_fields = ['match_score', 'rank', 'ats_breakdown', 'created_at']
