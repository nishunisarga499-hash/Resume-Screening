from django.conf import settings
from django.db import models

from apps.jobs.models import Skill


class CandidateProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='candidate_profile',
    )
    full_name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    degree = models.CharField(max_length=200, blank=True)
    college = models.CharField(max_length=200, blank=True)
    experience = models.PositiveIntegerField(default=0, help_text='Years of experience')
    github_link = models.URLField(blank=True)
    linkedin_link = models.URLField(blank=True)
    portfolio_link = models.URLField(blank=True)
    skills = models.ManyToManyField(Skill, blank=True, related_name='candidates')
    ats_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.full_name or self.user.username


class Resume(models.Model):
    candidate = models.ForeignKey(CandidateProfile, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to='resumes/')
    parsed_text = models.TextField(blank=True)
    parsed_skills = models.JSONField(default=list, blank=True)
    parsed_name = models.CharField(max_length=200, blank=True)
    parsed_email = models.EmailField(blank=True)
    parsed_phone = models.CharField(max_length=20, blank=True)
    parsed_education = models.TextField(blank=True)
    parsed_experience = models.TextField(blank=True)
    version = models.PositiveIntegerField(default=1)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_processed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f'Resume v{self.version} - {self.candidate}'
