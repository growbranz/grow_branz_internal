try:
    from .celery import app as celery_app  # optional dependency
    __all__ = ("celery_app",)
except ImportError:
    pass
