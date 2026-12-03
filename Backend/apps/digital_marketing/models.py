from django.conf import settings
from django.db import models
from apps.core.models import TimeStamped
from apps.crm.models import Customer
PLATFORMS = [(x,x) for x in ["Facebook","Instagram","LinkedIn","Other"]]
class MarketingClient(TimeStamped):
    customer = models.OneToOneField(Customer, on_delete=models.PROTECT, related_name="marketing_profile")  # one profile per customer: no duplicates
    package = models.CharField(max_length=100, blank=True); monthly_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    start_date = models.DateField(null=True, blank=True); end_date = models.DateField(null=True, blank=True)
    platforms = models.CharField(max_length=200, blank=True, help_text="Comma separated")
    status = models.CharField(max_length=10, default="Active", db_index=True, choices=[(x,x) for x in ["Active","Paused","Ended"]])
    notes = models.TextField(blank=True)
class ContentItem(TimeStamped):
    STATUSES = ["Idea","Content Pending","Design In Progress","Review","Approved","Scheduled","Published","Cancelled"]
    client = models.ForeignKey(MarketingClient, on_delete=models.CASCADE, related_name="content")
    platform = models.CharField(max_length=10, choices=PLATFORMS)
    content_type = models.CharField(max_length=10, choices=[(x,x) for x in ["Post","Reel","Story","Carousel","Video"]])
    title = models.CharField(max_length=200); caption = models.TextField(blank=True); description = models.TextField(blank=True)
    planned_date = models.DateField(db_index=True); published_date = models.DateField(null=True, blank=True)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    status = models.CharField(max_length=20, choices=[(x,x) for x in STATUSES], default="Idea", db_index=True)
    post_url = models.URLField(blank=True); remarks = models.TextField(blank=True)
    reach = models.PositiveIntegerField(default=0); impressions = models.PositiveIntegerField(default=0)
    likes = models.PositiveIntegerField(default=0); comments = models.PositiveIntegerField(default=0)
    shares = models.PositiveIntegerField(default=0); saves = models.PositiveIntegerField(default=0); video_views = models.PositiveIntegerField(default=0)
    class Meta: indexes = [models.Index(fields=["client","planned_date"])]
class Campaign(TimeStamped):
    name = models.CharField(max_length=200); client = models.ForeignKey(MarketingClient, on_delete=models.CASCADE, related_name="campaigns")
    platform = models.CharField(max_length=10, choices=PLATFORMS); objective = models.CharField(max_length=100, blank=True)
    start_date = models.DateField(null=True, blank=True); end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0); actual_spend = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=10, default="Planned", db_index=True, choices=[(x,x) for x in ["Planned","Active","Paused","Completed","Cancelled"]])
    leads_generated = models.PositiveIntegerField(default=0); remarks = models.TextField(blank=True)
