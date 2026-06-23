import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.candidates.models import CandidateProfile
from apps.jobs.models import Job, Skill
from apps.recruiters.models import Company


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
class TestAuthAPI:
    def test_register_candidate(self, api_client):
        response = api_client.post('/api/register/', {
            'username': 'newcandidate',
            'email': 'new@example.com',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
            'role': 'candidate',
        }, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert CandidateProfile.objects.filter(user__username='newcandidate').exists()

    def test_login(self, api_client, candidate_user):
        response = api_client.post('/api/login/', {
            'username': 'candidate_test',
            'password': 'testpass123',
        }, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data


@pytest.mark.django_db
class TestJobsAPI:
    def test_list_jobs_public(self, api_client, recruiter_user, company):
        Job.objects.create(
            title='Test Job',
            company=company,
            recruiter=recruiter_user,
            description='Test description',
            location='Remote',
        )
        response = api_client.get('/api/jobs/')
        assert response.status_code == status.HTTP_200_OK

    def test_create_job_recruiter(self, api_client, recruiter_user, company):
        api_client.force_authenticate(user=recruiter_user)
        skill = Skill.objects.create(name='Go')
        response = api_client.post('/api/jobs/', {
            'title': 'Go Developer',
            'company': company.id,
            'description': 'Go developer needed',
            'experience_required': 2,
            'location': 'Remote',
            'required_skill_ids': [skill.id],
        }, format='json')
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
class TestChatbotAPI:
    def test_chatbot_authenticated(self, api_client, candidate_user):
        api_client.force_authenticate(user=candidate_user)
        response = api_client.post('/api/chatbot/', {'message': 'resume tips'}, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert 'response' in response.data


@pytest.mark.django_db
class TestNotificationsAPI:
    def test_list_notifications(self, api_client, candidate_user):
        from apps.notifications.models import Notification
        Notification.objects.create(
            user=candidate_user,
            title='Test',
            message='Hello',
        )
        api_client.force_authenticate(user=candidate_user)
        response = api_client.get('/api/notifications/')
        assert response.status_code == status.HTTP_200_OK
