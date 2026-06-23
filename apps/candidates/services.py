from ai_engine import ATSScorer, ResumeParser
from apps.jobs.models import Skill


def process_resume_file(resume):
    """Parse resume file, update profile, and compute ATS score."""
    parser = ResumeParser()
    parsed = parser.parse(resume.file.path)

    resume.parsed_text = parsed['parsed_text']
    resume.parsed_name = parsed['parsed_name']
    resume.parsed_email = parsed['parsed_email']
    resume.parsed_phone = parsed['parsed_phone']
    resume.parsed_skills = parsed['parsed_skills']
    resume.parsed_education = parsed['parsed_education']
    resume.parsed_experience = parsed['parsed_experience']
    resume.is_processed = True
    resume.save()

    profile = resume.candidate
    if parsed['parsed_name'] and not profile.full_name:
        profile.full_name = parsed['parsed_name']
    if parsed['parsed_email'] and not profile.email:
        profile.email = parsed['parsed_email']
    if parsed['parsed_phone'] and not profile.phone:
        profile.phone = parsed['parsed_phone']

    for skill_name in parsed['parsed_skills']:
        skill, _ = Skill.objects.get_or_create(name=skill_name[:100])
        profile.skills.add(skill)

    scorer = ATSScorer()
    breakdown = scorer.score(
        parsed,
        profile_data={
            'email': profile.email,
            'phone': profile.phone,
            'degree': profile.degree,
            'college': profile.college,
            'experience': profile.experience,
            'linkedin_link': profile.linkedin_link,
            'github_link': profile.github_link,
            'portfolio_link': profile.portfolio_link,
            'skills': list(profile.skills.values_list('name', flat=True)),
        },
    )
    profile.ats_score = breakdown.get('total', 0)
    profile.save()
    return resume
