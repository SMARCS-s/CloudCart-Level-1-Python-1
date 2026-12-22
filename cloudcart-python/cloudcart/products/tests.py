from django.test import TestCase


class HealthTests(TestCase):
    def test_health_returns_ok(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")


class ProductApiTests(TestCase):
    def test_list_is_empty_at_first(self):
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_create_then_list(self):
        created = self.client.post(
            "/api/products/", {"name": "Notebook", "price": "4.50"}, content_type="application/json"
        )
        self.assertEqual(created.status_code, 201)
        listed = self.client.get("/api/products/")
        self.assertEqual([p["name"] for p in listed.json()], ["Notebook"])
