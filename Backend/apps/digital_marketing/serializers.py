from rest_framework import serializers
from .models import MarketingClient, ContentItem, Campaign
def _dates(d):
    s, e = d.get("start_date"), d.get("end_date")
    if s and e and e < s: raise serializers.ValidationError("End date cannot be before start date.")
    return d
class MarketingClientSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    class Meta: model = MarketingClient; fields = "__all__"; read_only_fields = ["created_by"]
    validate = lambda self, d: _dates(d)
class ContentItemSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="client.customer.name", read_only=True)
    class Meta: model = ContentItem; fields = "__all__"; read_only_fields = ["created_by"]
class CampaignSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="client.customer.name", read_only=True)
    class Meta: model = Campaign; fields = "__all__"; read_only_fields = ["created_by"]
    validate = lambda self, d: _dates(d)
