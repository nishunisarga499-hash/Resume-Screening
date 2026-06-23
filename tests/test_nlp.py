import pytest

from ai_engine.ats_scorer import ATSScorer
from ai_engine.matcher import ResumeMatcher
from ai_engine.recommender import JobRecommender
from ai_engine.resume_parser import ResumeParser
from ai_engine.chatbot import get_chatbot_response


class TestResumeParser:
    def test_extract_email(self):
        parser = ResumeParser()
        text = 'Contact: john.doe@example.com for more info'
        assert parser.extract_email(text) == 'john.doe@example.com'

    def test_extract_skills(self):
        parser = ResumeParser()
        text = 'Skills: Python, Django, React, Docker, AWS, Machine Learning'
        skills = parser.extract_skills(text)
        assert 'Python' in skills or 'python' in [s.lower() for s in skills]

    def test_extract_name(self):
        parser = ResumeParser()
        text = 'John Smith\njohn@email.com\nSoftware Engineer'
        name = parser.extract_name(text)
        assert 'John' in name


class TestResumeMatcher:
    def test_skill_match_full(self):
        matcher = ResumeMatcher()
        score = matcher.skill_match_score(['Python', 'Django'], ['Python', 'Django'])
        assert score == 1.0

    def test_skill_match_partial(self):
        matcher = ResumeMatcher()
        score = matcher.skill_match_score(['Python'], ['Python', 'Django', 'React'])
        assert 0 < score < 1.0

    def test_compute_match_score(self):
        matcher = ResumeMatcher()
        result = matcher.compute_match_score(
            resume_text='Python developer with Django and REST API experience',
            resume_skills=['Python', 'Django'],
            job_description='Looking for Python Django developer with REST API skills',
            job_skills=['Python', 'Django', 'REST API'],
            candidate_experience=3,
            required_experience=2,
            ats_score=75,
        )
        assert 'match_score' in result
        assert 0 <= result['match_score'] <= 100

    def test_rank_applications(self):
        matcher = ResumeMatcher()
        apps = [{'match_score': 80}, {'match_score': 95}, {'match_score': 60}]
        ranked = matcher.rank_applications(apps)
        assert ranked[0]['rank'] == 1
        assert ranked[0]['match_score'] == 95


class TestATSScorer:
    def test_ats_breakdown_keys(self):
        scorer = ATSScorer()
        breakdown = scorer.score(
            {'parsed_text': 'test', 'parsed_email': 'a@b.com', 'parsed_phone': '1234567890',
             'parsed_education': 'BS CS', 'parsed_experience': '5 years', 'parsed_skills': ['Python']},
            profile_data={'linkedin_link': 'https://linkedin.com/in/test'},
        )
        assert 'contact_info' in breakdown
        assert 'education_section' in breakdown
        assert 'total' in breakdown
        assert breakdown['contact_info'] == 20


class TestRecommender:
    def test_missing_skills(self):
        recommender = JobRecommender()
        missing = recommender.detect_missing_skills(['Python'], ['Python', 'Django', 'AWS'])
        assert 'Django' in missing
        assert 'AWS' in missing

    def test_resume_tips(self):
        recommender = JobRecommender()
        tips = recommender.resume_improvement_tips(
            {'parsed_text': 'resume'},
            {'contact_info': 5, 'education_section': 0, 'experience_section': 5,
             'skills_match': 10, 'linkedin': 0, 'github': 0, 'portfolio': 0},
        )
        assert len(tips) > 0


class TestChatbot:
    def test_resume_query(self):
        response = get_chatbot_response('How can I improve my resume?')
        assert 'resume' in response.lower()

    def test_default_response(self):
        response = get_chatbot_response('xyz random query abc')
        assert len(response) > 10
