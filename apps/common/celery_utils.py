import logging

from django.conf import settings

logger = logging.getLogger(__name__)


def is_broker_available() -> bool:
    """Quick Redis ping with a short timeout. Returns False if broker is unreachable."""
    if getattr(settings, 'CELERY_TASK_ALWAYS_EAGER', False):
        return False
    try:
        import redis

        client = redis.from_url(
            settings.CELERY_BROKER_URL,
            socket_connect_timeout=0.3,
            socket_timeout=0.3,
        )
        client.ping()
        return True
    except Exception:
        return False


def run_task(task_func, *args, **kwargs):
    """Enqueue via Celery when Redis is up; otherwise run synchronously without blocking."""
    if is_broker_available():
        try:
            return task_func.delay(*args, **kwargs)
        except Exception:
            logger.warning('Celery enqueue failed for %s — running synchronously.', task_func.__name__)

    logger.info('Redis unavailable — running %s synchronously.', task_func.__name__)
    return task_func.run(*args, **kwargs)
