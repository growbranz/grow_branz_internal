from rest_framework.test import APITestCase
from apps.accounts.models import User
class PersonalTests(APITestCase):
    def setUp(self):
        self.a = User.objects.create_user("a", password="Pass12345!", role="personal")
        self.b = User.objects.create_user("b", password="Pass12345!", role="personal")
        self.owner = User.objects.create_user("o", password="Pass12345!", role="owner")
        self.emp = User.objects.create_user("e", password="Pass12345!", role="employee")
    def login(self, u):
        t = self.client.post("/api/auth/login/", {"username": u, "password": "Pass12345!"}).data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {t}")
    def test_crud_all_resources(self):
        self.login("a")
        payloads = {"goals":{"title":"g"},"yearly-goals":{"title":"y","year":2026},"monthly-goals":{"title":"m","year":2026,"month":1},
          "weekly-tasks":{"title":"t","date":"2026-12-01"},"job-applications":{"company":"C","title":"Dev"},"dream-companies":{"name":"D"},
          "expenses":{"kind":"expense","category":"Food","amount":"10.50","date":"2026-11-01"},"assets":{"kind":"saving","name":"FD","amount":"500","date":"2026-11-01"}}
        for k, p in payloads.items():
            r = self.client.post(f"/api/personal/{k}/", p, format="json"); self.assertEqual(r.status_code, 201, (k, r.data))
            i = r.data["id"]
            self.assertEqual(self.client.patch(f"/api/personal/{k}/{i}/", {list(p)[0]: p[list(p)[0]]}, format="json").status_code, 200, k)
            self.assertEqual(self.client.delete(f"/api/personal/{k}/{i}/").status_code, 204, k)
    def test_data_isolation_even_from_owner(self):
        self.login("a"); i = self.client.post("/api/personal/goals/", {"title":"secret"}).data["id"]
        for u in ("b", "o"):
            self.login(u)
            self.assertEqual(self.client.get("/api/personal/goals/").data["count"], 0)
            self.assertEqual(self.client.get(f"/api/personal/goals/{i}/").status_code, 404)
            self.assertEqual(self.client.delete(f"/api/personal/goals/{i}/").status_code, 404)
    def test_employee_without_grant_forbidden(self):
        self.login("e"); self.assertEqual(self.client.get("/api/personal/goals/").status_code, 403)
    def test_cannot_link_other_users_goal(self):
        self.login("a"); g = self.client.post("/api/personal/goals/", {"title":"g"}).data["id"]
        self.login("b"); self.assertEqual(self.client.post("/api/personal/weekly-tasks/", {"title":"t","date":"2026-12-01","goal":g}).status_code, 400)
    def test_dashboard_and_filter(self):
        self.login("a")
        self.client.post("/api/personal/expenses/", {"kind":"income","category":"Pay","amount":"1000","date":__import__("datetime").date.today().isoformat()})
        self.client.post("/api/personal/weekly-tasks/", {"title":"old","date":"2020-01-01"})
        d = self.client.get("/api/personal/dashboard/").data
        self.assertEqual((d["tasks_overdue"], str(d["monthly_income"])), (1, "1000.00"))
        self.assertEqual(self.client.get("/api/personal/expenses/?kind=expense").data["count"], 0)
