from django.conf import settings
from django.db import models

from apps.recruiters.models import Company


class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Job(models.Model):
    title = models.CharField(max_length=200)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    description = models.TextField()
    required_skills = models.ManyToManyField(Skill, blank=True, related_name='jobs')
    experience_required = models.PositiveIntegerField(default=0, help_text='Years of experience required')
    location = models.CharField(max_length=120, blank=True)
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posted_jobs',
        limit_choices_to={'role': 'recruiter'},
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def is_fresher_friendly(self):
        return self.experience_required == 0

    def __str__(self):
        return f'{self.title} at {self.company.name}'
