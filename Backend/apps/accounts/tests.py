from django.core import mail
from apps.core.testutils import Base
from apps.core.models import AuditLog
from apps.accounts.models import User
class AccountTests(Base):
    def test_token_refresh(self):
        r = self.client.post("/api/auth/login/", {"username": "owner", "password": "Pass12345!"}).data
        self.assertIn("access", self.client.post("/api/auth/refresh/", {"refresh": r["refresh"]}).data)
    def test_forgot_and_reset_flow(self):
        self.client.post("/api/auth/forgot-password/", {"email": "o@x.com"})
        self.assertEqual(len(mail.outbox), 1)
        link = [l for l in mail.outbox[0].body.splitlines() if "reset-password" in l][0]
        uid = link.split("uid=")[1].split("&")[0]; token = link.split("token=")[1]
        self.assertEqual(self.client.post("/api/auth/reset-password/", {"uid": uid, "token": "bad", "new_password": "BrandNew12345!"}).status_code, 400)
        self.assertEqual(self.client.post("/api/auth/reset-password/", {"uid": uid, "token": token, "new_password": "BrandNew12345!"}).status_code, 200)
        self.login("owner", "BrandNew12345!")
        self.assertEqual(self.client.post("/api/auth/reset-password/", {"uid": uid, "token": token, "new_password": "Another12345!"}).status_code, 400)  # token single use
    def test_forgot_unknown_email_no_leak_no_mail(self):
        r = self.client.post("/api/auth/forgot-password/", {"email": "nobody@x.com"}); self.assertEqual(r.status_code, 200); self.assertEqual(len(mail.outbox), 0)
        self.client.post("/api/auth/forgot-password/", {"email": ""}); self.assertEqual(len(mail.outbox), 0)
    def test_user_management_owner_only(self):
        self.login("emp"); self.assertEqual(self.client.get("/api/users/").status_code, 403)
        self.login("owner")
        r = self.client.post("/api/users/", {"username": "new", "email": "n@x.com", "role": "employee", "password": "Pass12345!"}); self.assertEqual(r.status_code, 201)
        uid = r.data["id"]; self.assertNotIn("password", r.data)
        self.assertEqual(self.client.patch(f"/api/users/{uid}/", {"first_name": "N"}).data["first_name"], "N")
        self.assertEqual(self.client.delete(f"/api/users/{uid}/").status_code, 405)
    def test_deactivate_blocks_login_and_audited(self):
        self.login("owner"); self.client.post(f"/api/users/{self.emp.id}/deactivate/")
        self.client.credentials(); self.assertEqual(self.client.post("/api/auth/login/", {"username": "emp", "password": "Pass12345!"}).status_code, 401)
        self.login("owner"); self.client.post(f"/api/users/{self.emp.id}/activate/"); self.assertTrue(User.objects.get(pk=self.emp.id).is_active)
        self.assertTrue(AuditLog.objects.filter(action="deactivate").exists())
        self.assertEqual(self.client.post(f"/api/users/{self.owner.id}/deactivate/").status_code, 400)
    def test_admin_reset_password(self):
        self.login("owner"); self.assertEqual(self.client.post(f"/api/users/{self.emp.id}/reset-password/", {"new_password": "Reset12345!"}).status_code, 200)
        self.client.credentials(); self.login("emp", "Reset12345!")
    def test_permissions_endpoint_grants_access(self):
        self.login("emp"); self.assertEqual(self.client.get("/api/crm/customers/").status_code, 403)
        self.login("owner")
        r = self.client.put(f"/api/users/{self.emp.id}/permissions/", [{"module": "crm", "can_view": True}], format="json"); self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.put(f"/api/users/{self.emp.id}/permissions/", [{"module": "bogus"}], format="json").status_code, 400)
        self.login("emp"); self.assertEqual(self.client.get("/api/crm/customers/").status_code, 200)
        self.assertTrue(AuditLog.objects.filter(action="permission_change").exists())
    def test_profile_update_and_theme_validation(self):
        self.login("emp"); r = self.client.patch("/api/auth/me/", {"theme": "dark", "timezone": "UTC", "first_name": "E"}); self.assertEqual((r.data["theme"], r.data["timezone"]), ("dark", "UTC"))
        self.assertEqual(self.client.patch("/api/auth/me/", {"theme": "pink"}).status_code, 400)
    def test_login_audited_and_roles(self):
        self.login("owner"); self.assertTrue(AuditLog.objects.filter(action="login", user=self.owner).exists())
        self.assertEqual(len(self.client.get("/api/roles/").data), 3); self.assertEqual(len(self.client.get("/api/permissions/").data["modules"]), 4)
