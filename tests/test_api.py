import unittest

from main import app


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config.update(TESTING=True)

    def setUp(self):
        self.client = app.test_client()

    def post_json(self, path, payload):
        return self.client.post(path, json=payload)

    def test_health_and_home_routes(self):
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_validate_each_supported_algorithm(self):
        cases = (
            ("luhn", "4242 4242 4242 4242"),
            ("ean13", "4006381333931"),
            ("isbn10", "0306406152"),
        )
        for algorithm, value in cases:
            with self.subTest(algorithm=algorithm):
                response = self.post_json(
                    "/api/validate",
                    {"type": algorithm, "value": value},
                )
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.get_json()["valid"])

    def test_invalid_input_returns_clear_error(self):
        response = self.post_json(
            "/api/validate",
            {"type": "luhn", "value": "not a number"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["ok"])

    def test_luhn_response_does_not_echo_card_number(self):
        response = self.post_json(
            "/api/validate",
            {"type": "luhn", "value": "4242424242424242"},
        )
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("last4", body)
        self.assertNotIn("normalized", body)
        self.assertNotIn("4242424242424242", response.get_data(as_text=True))

    def test_simulation_requires_a_valid_starting_value(self):
        response = self.post_json(
            "/api/simulate",
            {"type": "ean13", "value": "4006381333932"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("valid number", response.get_json()["error"])

    def test_luhn_simulation_hides_values(self):
        response = self.post_json(
            "/api/simulate",
            {
                "type": "luhn",
                "value": "4242424242424242",
                "mutations": ["single_digit"],
            },
        )
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("original", body["reports"][0]["examples"][0])
        self.assertNotIn("changed", body["reports"][0]["examples"][0])


if __name__ == "__main__":
    unittest.main()
