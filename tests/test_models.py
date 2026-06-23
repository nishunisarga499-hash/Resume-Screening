import pytest
from django.contrib.auth import get_user_model

from apps.applications.models import Application
from apps.candidates.models import CandidateProfile
from apps.jobs.models import Job, Skill
from apps.notifications.models import Notification

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_candidate(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='pass12345',
            role='candidate',
        )
        assert user.is_candidate
        assert not user.is_recruiter

    def test_role_properties(self, recruiter_user):
        assert recruiter_user.is_recruiter


@pytest.mark.django_db
class TestApplicationModel:
    def test_unique_application(self, candidate_user, recruiter_user, company):
        profile = candidate_user.candidate_profile
        job = Job.objects.create(
            title='Dev',
            company=company,
            recruiter=recruiter_user,
            description='Dev job',
        )
        Application.objects.create(candidate=profile, job=job)
        with pytest.raises(Exception):
            Application.objects.create(candidate=profile, job=job)


@pytest.mark.django_db
class TestNotificationModel:
    def test_create_notification(self, candidate_user):
        n = Notification.objects.create(
            user=candidate_user,
            title='Welcome',
            message='Welcome to the platform',
        )
        assert not n.is_read
