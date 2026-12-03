from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjVE
from django.core.mail import send_mail
from django.db import transaction
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import MethodNotAllowed, AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from apps.core.audit import audit
from apps.core.mixins import AuditMixin
from apps.core.permissions import ModulePermissionRequired
from .models import User, ModulePermission, MODULES
PERM_FIELDS = ["module","can_view","can_create","can_edit","can_delete","can_export"]
PREF = ["first_name","last_name","email","date_format","timezone","theme","notifications_enabled"]
class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request, *a, **k):
        email = request.data.get("email", request.data.get("username", "")).strip()
        password = request.data.get("password", "")
        if not email or not password:
            return Response({"detail": "Email and password are required."}, status=400)
        user = User.objects.filter(email__iexact=email).first()
        if not user or not user.check_password(password):
            return Response({"detail": "Invalid username or password."}, status=401)
        if not user.is_active:
            return Response({"detail": "This account has been deactivated."}, status=401)
        refresh = RefreshToken.for_user(user)
        audit(user, "login", "accounts")
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {"id": user.id, "username": user.username, "email": user.email, "role": user.role}
        })
class Me(APIView):
    def _data(self, u):
        return {"id": u.id, "username": u.username, "role": u.role, "modules": list(u.module_perms.values(*PERM_FIELDS)), **{f: getattr(u, f) for f in PREF}}
    def get(self, request): return Response(self._data(request.user))
    def patch(self, request):
        u = request.user
        if request.data.get("theme", "light") not in ("light", "dark"): return Response({"theme": "Must be light or dark."}, status=400)
        for f in PREF:
            if f in request.data: setattr(u, f, request.data[f])
        u.save(); audit(u, "profile_update", "accounts", "User", u.pk); return Response(self._data(u))
class ChangePassword(APIView):
    def post(self, request):
        u = request.user; d = request.data
        if not u.check_password(d.get("old_password", "")): return Response({"old_password": "Incorrect."}, status=400)
        try: validate_password(d.get("new_password", ""), u)
        except DjVE as e: return Response({"new_password": list(e.messages)}, status=400)
        u.set_password(d["new_password"]); u.save(); audit(u, "password_change", "accounts", "User", u.pk)
        return Response({"detail": "Password changed."})
class ForgotPassword(APIView):
    permission_classes = [AllowAny]; authentication_classes = []
    def post(self, request):
        email = str(request.data.get("email", "")).strip()
        if email:
            for u in User.objects.filter(email__iexact=email, is_active=True):
                uid = urlsafe_base64_encode(force_bytes(u.pk)); token = default_token_generator.make_token(u)
                send_mail("Reset your Grow Branz password",
                    f"Open this link to set a new password:\n{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}",
                    settings.DEFAULT_FROM_EMAIL, [u.email])
        return Response({"detail": "If the email exists, a reset link has been sent."})
class ResetPassword(APIView):
    permission_classes = [AllowAny]; authentication_classes = []
    def post(self, request):
        try: u = User.objects.get(pk=force_str(urlsafe_base64_decode(request.data.get("uid", ""))))
        except Exception: return Response({"detail": "Invalid link."}, status=400)
        if not default_token_generator.check_token(u, request.data.get("token", "")): return Response({"detail": "Invalid or expired link."}, status=400)
        try: validate_password(request.data.get("new_password", ""), u)
        except DjVE as e: return Response({"new_password": list(e.messages)}, status=400)
        u.set_password(request.data["new_password"]); u.save(); audit(u, "password_reset", "accounts", "User", u.pk)
        return Response({"detail": "Password updated."})
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)
    module_permissions = serializers.SerializerMethodField()
    class Meta:
        model = User; fields = ["id","username","email","first_name","last_name","role","is_active","password","module_permissions","last_login"]
        read_only_fields = ["last_login"]
    def get_module_permissions(self, o): return list(o.module_perms.values(*PERM_FIELDS))
    def create(self, d):
        pw = d.pop("password", None); u = User(**d)
        u.set_password(pw) if pw else u.set_unusable_password(); u.save(); return u
    def update(self, inst, d):
        pw = d.pop("password", None)
        for k, v in d.items(): setattr(inst, k, v)
        if pw: inst.set_password(pw)
        inst.save(); return inst
class UserViewSet(AuditMixin, viewsets.ModelViewSet):
    module = "settings"; permission_classes = [ModulePermissionRequired]
    queryset = User.objects.all().order_by("id"); serializer_class = UserSerializer
    search_fields = ["username","email","first_name","last_name"]; filterset_fields = ["role","is_active"]
    def destroy(self, request, *a, **k): raise MethodNotAllowed("DELETE", detail="Deactivate the user instead.")
    def _set_active(self, request, active):
        u = self.get_object()
        if u.pk == request.user.pk and not active: return Response({"detail": "You cannot deactivate yourself."}, status=400)
        u.is_active = active; u.save(update_fields=["is_active"])
        audit(request.user, "activate" if active else "deactivate", "settings", "User", u.pk, u.username)
        return Response(UserSerializer(u).data)
    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None): return self._set_active(request, True)
    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None): return self._set_active(request, False)
    @action(detail=True, methods=["post"], url_path="reset-password")
    def reset_password(self, request, pk=None):
        u = self.get_object()
        try: validate_password(request.data.get("new_password", ""), u)
        except DjVE as e: return Response({"new_password": list(e.messages)}, status=400)
        u.set_password(request.data["new_password"]); u.save(); audit(request.user, "password_reset", "settings", "User", u.pk, u.username)
        return Response({"detail": "Password reset."})
    @action(detail=True, methods=["get", "put"])
    def permissions(self, request, pk=None):
        u = self.get_object()
        if request.method == "PUT":
            valid = {m for m, _ in MODULES}; rows = request.data if isinstance(request.data, list) else []
            if any(r.get("module") not in valid for r in rows): return Response({"detail": "Unknown module."}, status=400)
            with transaction.atomic():
                u.module_perms.all().delete()
                ModulePermission.objects.bulk_create([ModulePermission(user=u, **{k: r[k] for k in PERM_FIELDS if k in r}) for r in rows])
            audit(request.user, "permission_change", "settings", "User", u.pk, u.username)
        return Response(list(u.module_perms.values(*PERM_FIELDS)))
class RolesView(APIView):
    def get(self, request):
        return Response([{"role": "owner", "label": "Owner / Admin", "description": "Full access to every module."},
          {"role": "employee", "label": "Employee", "description": "Only the modules and actions granted by the owner."},
          {"role": "personal", "label": "Personal User", "description": "Own personal data only."}])
class PermissionsMatrixView(APIView):
    def get(self, request):
        return Response({"modules": [{"key": k, "label": l} for k, l in MODULES], "actions": ["view","create","edit","delete","export"]})
