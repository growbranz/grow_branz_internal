from datetime import date
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import AuditLog, Notification
from .notifications import generate
from .permissions import ModulePermissionRequired, has_module
class NotificationSerializer(serializers.ModelSerializer):
    class Meta: model = Notification; fields = ["id","kind","message","is_read","created_at"]
class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer; filterset_fields = ["is_read","kind"]
    def get_queryset(self): return Notification.objects.filter(user=self.request.user)
    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        n = self.get_object(); n.is_read = True; n.save(update_fields=["is_read"]); return Response({"ok": True})
    @action(detail=False, methods=["post"], url_path="read-all")
    def read_all(self, request):
        return Response({"updated": self.get_queryset().filter(is_read=False).update(is_read=True)})
    @action(detail=False, methods=["post"])
    def generate(self, request): return Response({"created": generate(request.user)})
    @action(detail=False, methods=["get"], url_path="unread-count")
    def unread_count(self, request):
        generate(request.user); return Response({"count": self.get_queryset().filter(is_read=False).count()})
class AuditSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True, default="")
    class Meta: model = AuditLog; fields = ["id","username","action","module","model","record_id","detail","created_at"]
class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    module = "settings"; permission_classes = [ModulePermissionRequired]
    queryset = AuditLog.objects.select_related("user"); serializer_class = AuditSerializer
    filterset_fields = ["action","module","user"]; search_fields = ["detail","model"]
class CommonDashboard(APIView):
    def get(self, request):
        u = request.user; out = {"welcome": f"Welcome back, {u.first_name or u.username}"}
        if has_module(u, "crm"):
            from apps.crm.services import crm_stats; out.update(crm_stats())
        if has_module(u, "personal"):
            from apps.personal.services import personal_stats; out.update(personal_stats(u))
        if has_module(u, "marketing"):
            from apps.digital_marketing.services import marketing_stats; out.update(marketing_stats())
        out["recent_activities"] = [{**a, "created_at": a["created_at"].isoformat()} for a in
            AuditLog.objects.filter(user=u).values("action","module","model","detail","created_at")[:10]]
        return Response(out)
