import logging

from celery import shared_task

from apps.common.celery_utils import run_task

logger = logging.getLogger(__name__)


def enqueue_resume_processing(resume_id: int):
    return run_task(process_resume, resume_id)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def process_resume(self, resume_id: int):
    from apps.candidates.models import Resume
    from apps.candidates.services import process_resume_file

    try:
        resume = Resume.objects.select_related('candidate').get(pk=resume_id)
        process_resume_file(resume)
        return {'status': 'success', 'resume_id': resume_id}
    except Resume.DoesNotExist:
        logger.error('Resume %s not found', resume_id)
        return {'status': 'error', 'message': 'Resume not found'}
    except Exception as exc:
        logger.exception('Error processing resume %s', resume_id)
        raise self.retry(exc=exc)


@shared_task
def process_pending_resumes():
    from apps.candidates.models import Resume
    from apps.common.celery_utils import run_task

    pending = Resume.objects.filter(is_processed=False)[:50]
    for resume in pending:
        run_task(process_resume, resume.id)
    return {'processed_queued': pending.count()}


@shared_task
def generate_recommendations():
    from apps.candidates.models import CandidateProfile
    from apps.notifications.models import Notification
    from apps.jobs.models import Job
    from ai_engine.recommender import JobRecommender

    recommender = JobRecommender()
    jobs = list(
        Job.objects.filter(is_active=True).values(
            'id', 'title', 'location', 'company__name',
        )
    )
    for job in jobs:
        job['company'] = job.pop('company__name')
        job['required_skills'] = list(
            Job.objects.get(pk=job['id']).required_skills.values_list('name', flat=True)
        )

    count = 0
    for profile in CandidateProfile.objects.select_related('user').all():
        skills = list(profile.skills.values_list('name', flat=True))
        recs = recommender.recommend_jobs(skills, jobs, top_n=3)
        if recs and recs[0]['match_percentage'] >= 60:
            Notification.objects.create(
                user=profile.user,
                title='New Job Recommendation',
                message=f"We found a great match: {recs[0]['title']} at {recs[0]['company']} "
                        f"({recs[0]['match_percentage']}% skill match).",
            )
            count += 1
    return {'notifications_sent': count}
