import pytest
from django.contrib.auth import get_user_model

from apps.candidates.models import CandidateProfile
from apps.jobs.models import Skill
from apps.recruiters.models import Company, RecruiterProfile

User = get_user_model()


@pytest.fixture
def skill(db):
    return Skill.objects.create(name='Python')


@pytest.fixture
def company(db):
    return Company.objects.create(name='Test Corp', description='Test company')


@pytest.fixture
def recruiter_user(db, company):
    user = User.objects.create_user(
        username='recruiter_test',
        email='recruiter@test.com',
        password='testpass123',
        role='recruiter',
        is_verified=True,
    )
    RecruiterProfile.objects.create(user=user, company=company, title='HR Manager')
    return user


@pytest.fixture
def candidate_user(db):
    user = User.objects.create_user(
        username='candidate_test',
        email='candidate@test.com',
        password='testpass123',
        role='candidate',
        is_verified=True,
    )
    CandidateProfile.objects.create(
        user=user,
        full_name='Test Candidate',
        email='candidate@test.com',
        experience=3,
    )
    return user
