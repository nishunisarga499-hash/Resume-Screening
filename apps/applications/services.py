from ai_engine import ATSScorer, ResumeMatcher
from apps.notifications.tasks import enqueue_notification


def score_application(application):
    """Compute match score, ATS breakdown, and update rankings for the job."""
    resume = application.resume
    job = application.job
    candidate = application.candidate

    if not resume or not resume.is_processed:
        return application

    job_skills = list(job.required_skills.values_list('name', flat=True))
    resume_skills = resume.parsed_skills or list(candidate.skills.values_list('name', flat=True))

    scorer = ATSScorer()
    ats_breakdown = scorer.score(
        {
            'parsed_text': resume.parsed_text,
            'parsed_skills': resume_skills,
            'parsed_education': resume.parsed_education,
            'parsed_experience': resume.parsed_experience,
            'parsed_email': resume.parsed_email,
            'parsed_phone': resume.parsed_phone,
        },
        profile_data={
            'email': candidate.email,
            'phone': candidate.phone,
            'degree': candidate.degree,
            'college': candidate.college,
            'experience': candidate.experience,
            'linkedin_link': candidate.linkedin_link,
            'github_link': candidate.github_link,
            'portfolio_link': candidate.portfolio_link,
            'skills': resume_skills,
        },
        job_skills=job_skills,
    )

    matcher = ResumeMatcher()
    result = matcher.compute_match_score(
        resume_text=resume.parsed_text,
        resume_skills=resume_skills,
        job_description=job.description,
        job_skills=job_skills,
        candidate_experience=candidate.experience,
        required_experience=job.experience_required,
        ats_score=ats_breakdown.get('total', 0),
    )

    application.match_score = result['match_score']
    application.ats_breakdown = {**ats_breakdown, **result}
    application.save()

    _update_job_rankings(job)
    enqueue_notification(
        application.job.recruiter_id,
        'New Application Received',
        f'{candidate.full_name or candidate.user.username} applied for {job.title} '
        f'(Match: {application.match_score}%).',
    )
    enqueue_notification(
        candidate.user_id,
        'Application Submitted',
        f'Your application for {job.title} has been submitted. Match score: {application.match_score}%.',
    )
    return application


def _update_job_rankings(job):
    applications = list(job.applications.order_by('-match_score'))
    for idx, app in enumerate(applications, start=1):
        if app.rank != idx:
            app.rank = idx
            app.save(update_fields=['rank'])
