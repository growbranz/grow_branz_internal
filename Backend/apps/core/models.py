from django.conf import settings
from django.db import models
class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    class Meta: abstract = True

class AuditLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    action = models.CharField(max_length=30, db_index=True); module = models.CharField(max_length=30, blank=True, db_index=True)
    model = models.CharField(max_length=60, blank=True); record_id = models.CharField(max_length=40, blank=True)
    detail = models.CharField(max_length=300, blank=True); created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    class Meta: ordering = ["-id"]
class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=30, db_index=True); message = models.CharField(max_length=300)
    key = models.CharField(max_length=80); is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: unique_together = ("user", "key"); ordering = ["-id"]
