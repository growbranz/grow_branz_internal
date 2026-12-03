try:
    from celery import shared_task
except ImportError:  # Celery optional
    def shared_task(f): return f
@shared_task
def generate_all_notifications():
    from apps.accounts.models import User
    from .notifications import generate
    return sum(generate(u) for u in User.objects.filter(is_active=True))
