import os
from celery import Celery
from celery.schedules import crontab
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
app = Celery('resume_screening_system')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
app.conf.beat_schedule = {
    'process-pending-resumes-every-5-minutes': {'task': 'apps.candidates.tasks.process_pending_resumes', 'schedule': crontab(minute='*/5')},
    'send-daily-notifications': {'task': 'apps.notifications.tasks.send_daily_notifications', 'schedule': crontab(hour=9, minute=0)},
    'generate-job-recommendations': {'task': 'apps.candidates.tasks.generate_recommendations', 'schedule': crontab(hour=10, minute=0)},
}
@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
