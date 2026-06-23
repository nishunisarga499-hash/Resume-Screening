from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from apps.candidates.models import CandidateProfile
from apps.jobs.models import Job, Skill
from apps.recruiters.models import Company, RecruiterProfile

User = get_user_model()

SKILLS = [
    'Python', 'Java', 'JavaScript', 'React', 'Django', 'SQL', 'PostgreSQL',
    'Docker', 'Kubernetes', 'AWS', 'Machine Learning', 'Data Science',
    'Node.js', 'TypeScript', 'Git', 'REST API', 'Agile', 'Linux',
    'HTML', 'CSS',
]

COMPANIES = [
    ('TechNova Inc', 'https://technova.example.com', 'Leading software innovation company.'),
    ('DataPulse Analytics', 'https://datapulse.example.com', 'Big data and analytics solutions.'),
]

JOBS = [
    ('Senior Python Developer', 5, 'New York, NY'),
    ('Full Stack Engineer', 3, 'San Francisco, CA'),
    ('Data Scientist', 4, 'Remote'),
    ('DevOps Engineer', 3, 'Austin, TX'),
    ('Frontend React Developer', 2, 'Chicago, IL'),
    ('Backend Django Developer', 3, 'Seattle, WA'),
    ('ML Engineer', 4, 'Boston, MA'),
    ('Cloud Architect', 6, 'Remote'),
    ('QA Automation Engineer', 2, 'Denver, CO'),
    ('Product Manager', 5, 'Los Angeles, CA'),
]

FRESHER_JOBS = [
    (
        'Graduate Trainee - Software Engineer',
        'Remote',
        'Open to fresh graduates (0–1 years). Training provided on Python, Django, and Git. '
        'B.Tech/BE/M.Tech in CS or related field. Strong problem-solving and willingness to learn.',
        ['Python', 'Django', 'Git', 'SQL'],
    ),
    (
        'Junior Frontend Developer (Fresher)',
        'Bangalore, India',
        'Fresher-friendly role for candidates with HTML, CSS, and JavaScript fundamentals. '
        'Internship or academic projects count as experience. Mentorship from senior engineers.',
        ['HTML', 'CSS', 'JavaScript', 'React'],
    ),
    (
        'Associate Data Analyst (Fresher)',
        'Hyderabad, India',
        'Entry-level analytics role — no prior work experience required. '
        'Knowledge of SQL, Excel, and basic Python preferred. Freshers with relevant coursework welcome.',
        ['SQL', 'Python', 'Data Science', 'HTML'],
    ),
    (
        'Junior QA Engineer (Fresher)',
        'Pune, India',
        'Hiring fresh graduates for manual and automation testing. '
        '0 years experience required. Training on test automation tools provided.',
        ['Java', 'SQL', 'Git', 'Agile'],
    ),
    (
        'Backend Developer Intern (Fresher)',
        'Remote',
        '6-month internship with full-time conversion for final-year students and recent graduates. '
        'Work on REST APIs with Django. Campus placements and freshers encouraged to apply.',
        ['Python', 'Django', 'REST API', 'PostgreSQL'],
    ),
    (
        'Entry Level Java Developer (Fresher)',
        'Chennai, India',
        'Fresher hiring batch — 0 years experience. OOP concepts, Core Java, and SQL basics required. '
        'Comprehensive onboarding and certification support included.',
        ['Java', 'SQL', 'Git', 'Linux'],
    ),
]

CANDIDATES = [
    ('alice_dev', 'Alice Johnson', 3, 'B.Tech CS', 'MIT'),
    ('bob_coder', 'Bob Smith', 5, 'B.Sc IT', 'Stanford'),
    ('carol_data', 'Carol Williams', 4, 'M.Sc Data Science', 'Berkeley'),
    ('dave_fullstack', 'Dave Brown', 2, 'B.Tech', 'Georgia Tech'),
    ('eva_frontend', 'Eva Davis', 3, 'B.Des', 'RISD'),
    ('frank_devops', 'Frank Miller', 6, 'B.E.', 'Carnegie Mellon'),
    ('grace_ml', 'Grace Wilson', 4, 'PhD CS', 'Caltech'),
    ('henry_junior', 'Henry Moore', 0, 'B.Tech', 'UT Austin'),
    ('fresher_amy', 'Amy Patel', 0, 'B.Tech CS', 'NIT Surat'),
    ('iris_backend', 'Iris Taylor', 5, 'M.Tech', 'IIT Delhi'),
    ('jack_cloud', 'Jack Anderson', 7, 'B.Sc', 'University of Washington'),
]


class Command(BaseCommand):
    help = 'Seed database with skills, recruiters, candidates, and jobs'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        skills = {}
        for name in SKILLS:
            skill, _ = Skill.objects.get_or_create(name=name)
            skills[name] = skill
        self.stdout.write(self.style.SUCCESS(f'Created {len(skills)} skills'))

        companies = []
        for name, website, desc in COMPANIES:
            company, _ = Company.objects.get_or_create(
                name=name,
                defaults={'website': website, 'description': desc},
            )
            companies.append(company)

        recruiters = []
        for i, company in enumerate(companies):
            username = f'recruiter{i + 1}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@example.com',
                    'role': 'recruiter',
                    'is_verified': True,
                },
            )
            if created:
                user.set_password('recruiter123')
                user.save()
            profile, _ = RecruiterProfile.objects.get_or_create(
                user=user,
                defaults={'company': company, 'title': 'Senior Recruiter'},
            )
            if not profile.company:
                profile.company = company
                profile.save()
            recruiters.append(user)
        self.stdout.write(self.style.SUCCESS(f'Created {len(recruiters)} recruiters (password: recruiter123)'))

        for username, full_name, exp, degree, college in CANDIDATES:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@example.com',
                    'role': 'candidate',
                    'is_verified': True,
                },
            )
            if created:
                user.set_password('candidate123')
                user.save()
            profile, _ = CandidateProfile.objects.get_or_create(
                user=user,
                defaults={
                    'full_name': full_name,
                    'email': f'{username}@example.com',
                    'experience': exp,
                    'degree': degree,
                    'college': college,
                    'ats_score': 50 + exp * 5,
                },
            )
            skill_subset = list(skills.values())[::2][:5]
            profile.skills.set(skill_subset)

        self.stdout.write(self.style.SUCCESS('Created 11 candidates (password: candidate123)'))

        skill_list = list(skills.values())
        for i, (title, exp_req, location) in enumerate(JOBS):
            recruiter = recruiters[i % len(recruiters)]
            company = companies[i % len(companies)]
            job, created = Job.objects.get_or_create(
                title=title,
                company=company,
                recruiter=recruiter,
                defaults={
                    'description': f'We are hiring a {title} to join our growing team at {company.name}. '
                                   f'Required experience: {exp_req}+ years. Work with modern tech stack.',
                    'experience_required': exp_req,
                    'location': location,
                    'is_active': True,
                },
            )
            if created:
                job.required_skills.set(skill_list[i:i + 4])

        fresher_count = 0
        for i, (title, location, description, skill_names) in enumerate(FRESHER_JOBS):
            recruiter = recruiters[i % len(recruiters)]
            company = companies[i % len(companies)]
            job, created = Job.objects.get_or_create(
                title=title,
                company=company,
                recruiter=recruiter,
                defaults={
                    'description': description,
                    'experience_required': 0,
                    'location': location,
                    'is_active': True,
                },
            )
            if created:
                job_skills = [skills[name] for name in skill_names if name in skills]
                job.required_skills.set(job_skills)
                fresher_count += 1

        self.stdout.write(self.style.SUCCESS(f'Created {len(JOBS)} experienced jobs'))
        self.stdout.write(self.style.SUCCESS(f'Created {fresher_count} fresher-friendly jobs (0 yrs experience)'))
        self.stdout.write(self.style.SUCCESS('Seed complete!'))
