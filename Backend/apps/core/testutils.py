from rest_framework.test import APITestCase
from apps.accounts.models import User, ModulePermission
class Base(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", "o@x.com", "Pass12345!", role="owner")
        self.emp = User.objects.create_user("emp", "e@x.com", "Pass12345!", role="employee")
    def login(self, u, p="Pass12345!"):
        t = self.client.post("/api/auth/login/", {"username": u, "password": p}).data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {t}")
    def grant(self, user, module, **flags): return ModulePermission.objects.create(user=user, module=module, **flags)
