from django.conf import settings
from django.db import models
U = settings.AUTH_USER_MODEL
PRIORITY = [(x,x) for x in ["Low","Medium","High","Critical"]]
class Owned(models.Model):
    owner = models.ForeignKey(U, on_delete=models.CASCADE, related_name="+", editable=False)
    created_at = models.DateTimeField(auto_now_add=True); updated_at = models.DateTimeField(auto_now=True)
    class Meta: abstract = True
GSTATUS = [(x,x) for x in ["Not Started","In Progress","On Hold","Completed"]]
class YearlyGoal(Owned):
    title = models.CharField(max_length=200); description = models.TextField(blank=True)
    year = models.PositiveIntegerField(db_index=True); target = models.CharField(max_length=200, blank=True)
    progress = models.PositiveSmallIntegerField(default=0); status = models.CharField(max_length=15, choices=GSTATUS, default="Not Started")
class MonthlyGoal(Owned):
    title = models.CharField(max_length=200); description = models.TextField(blank=True)
    year = models.PositiveIntegerField(); month = models.PositiveSmallIntegerField()
    yearly_goal = models.ForeignKey(YearlyGoal, null=True, blank=True, on_delete=models.SET_NULL, related_name="monthly_goals")
    progress = models.PositiveSmallIntegerField(default=0); status = models.CharField(max_length=15, choices=GSTATUS, default="Not Started")
    class Meta: indexes = [models.Index(fields=["owner","year","month"])]
class Goal(Owned):
    title = models.CharField(max_length=200); description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True); target_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY, default="Medium")
    progress = models.PositiveSmallIntegerField(default=0); status = models.CharField(max_length=15, choices=GSTATUS, default="Not Started")
class WeeklyTask(Owned):
    title = models.CharField(max_length=200); description = models.TextField(blank=True)
    date = models.DateField(db_index=True); priority = models.CharField(max_length=10, choices=PRIORITY, default="Medium")
    status = models.CharField(max_length=15, choices=[(x,x) for x in ["To Do","In Progress","Completed","Cancelled"]], default="To Do", db_index=True)
    goal = models.ForeignKey(Goal, null=True, blank=True, on_delete=models.SET_NULL)
class JobApplication(Owned):
    company = models.CharField(max_length=200); title = models.CharField(max_length=200)
    description = models.TextField(blank=True); location = models.CharField(max_length=200, blank=True)
    work_mode = models.CharField(max_length=20, blank=True); url = models.URLField(blank=True)
    expected_ctc = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    applied_date = models.DateField(null=True, blank=True); recruiter_name = models.CharField(max_length=100, blank=True)
    recruiter_email = models.EmailField(blank=True); follow_up_date = models.DateField(null=True, blank=True)
    interview_date = models.DateTimeField(null=True, blank=True); notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="Interested", db_index=True, choices=[(x,x) for x in
        ["Interested","Applied","Shortlisted","Interview Scheduled","Technical Round","HR Round","Selected","Rejected","On Hold"]])
class DreamCompany(Owned):
    name = models.CharField(max_length=200); website = models.URLField(blank=True); notes = models.TextField(blank=True)
class Transaction(Owned):
    kind = models.CharField(max_length=10, choices=[("income","Income"),("expense","Expense")], db_index=True)
    category = models.CharField(max_length=100); amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(db_index=True); description = models.CharField(max_length=300, blank=True)
class AssetRecord(Owned):
    kind = models.CharField(max_length=12, choices=[("asset","Asset"),("saving","Saving"),("investment","Investment")], db_index=True)
    name = models.CharField(max_length=200); amount = models.DecimalField(max_digits=14, decimal_places=2)
    date = models.DateField(); description = models.CharField(max_length=300, blank=True)
