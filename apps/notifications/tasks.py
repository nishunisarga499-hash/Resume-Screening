import logging

from celery import shared_task

from apps.common.celery_utils import run_task

logger = logging.getLogger(__name__)


def enqueue_notification(user_id: int, title: str, message: str):
    return run_task(send_notification, user_id, title, message)


@shared_task
def send_notification(user_id: int, title: str, message: str):
    from django.contrib.auth import get_user_model
    from apps.notifications.models import Notification

    User = get_user_model()
    try:
        user = User.objects.get(pk=user_id)
        Notification.objects.create(user=user, title=title, message=message)
        return {'status': 'success', 'user_id': user_id}
    except User.DoesNotExist:
        return {'status': 'error', 'message': 'User not found'}


@shared_task
def send_daily_notifications():
    from django.contrib.auth import get_user_model
    from apps.notifications.models import Notification

    User = get_user_model()
    count = 0
    for user in User.objects.filter(role='candidate', is_active=True):
        unread = user.notifications.filter(is_read=False).count()
        if unread > 0:
            Notification.objects.create(
                user=user,
                title='Unread Notifications Reminder',
                message=f'You have {unread} unread notification(s). Check your dashboard.',
            )
            count += 1
    return {'reminders_sent': count}
