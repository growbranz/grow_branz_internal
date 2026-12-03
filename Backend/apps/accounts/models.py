from django.contrib.auth.models import AbstractUser
from django.db import models
MODULES = [("personal","Personal"),("crm","Business CRM"),("marketing","Digital Marketing"),("settings","General Settings")]
class User(AbstractUser):
    ROLES = [("owner","Owner / Admin"),("employee","Employee"),("personal","Personal User")]
    role = models.CharField(max_length=10, choices=ROLES, default="employee")
    date_format = models.CharField(max_length=20, default="DD/MM/YYYY")
    timezone = models.CharField(max_length=50, default="Asia/Kolkata")
    theme = models.CharField(max_length=5, default="light")
    notifications_enabled = models.BooleanField(default=True)
class ModulePermission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="module_perms")
    module = models.CharField(max_length=20, choices=MODULES)
    can_view = models.BooleanField(default=False); can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False); can_delete = models.BooleanField(default=False)
    can_export = models.BooleanField(default=False)
    class Meta: unique_together = ("user","module")
