from django.db import models

from apps.applications.models import Application


class Interview(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='interviews')
    date_time = models.DateTimeField()
    location_or_link = models.CharField(max_length=500)
    notes = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date_time']

    def __str__(self):
        return f'Interview for {self.application} at {self.date_time}'
