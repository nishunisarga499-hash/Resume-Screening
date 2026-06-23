from django.contrib import admin

from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'date_time', 'location_or_link', 'completed']
    list_filter = ['completed', 'date_time']
    search_fields = ['application__candidate__full_name', 'application__job__title']
