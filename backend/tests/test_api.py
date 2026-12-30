import unittest
from fastapi.testclient import TestClient
from app.main import app


class TestGeoLensAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_ctx = TestClient(app)
        cls.client = cls.client_ctx.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_ctx.__exit__(None, None, None)

    def test_health(self):
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "ok")

    def test_companies_and_exposures(self):
        listing = self.client.get("/api/v1/companies/")
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(len(listing.json()), 30)

        nvda = self.client.get("/api/v1/companies/NVDA")
        self.assertEqual(nvda.status_code, 200)
        self.assertIsNotNone(nvda.json()["latest_price"])

        missing = self.client.get("/api/v1/companies/DOESNOTEXIST")
        self.assertEqual(missing.status_code, 404)

        exposures = self.client.get("/api/v1/companies/NVDA/exposures")
        self.assertEqual(exposures.status_code, 200)
        self.assertGreater(len(exposures.json()), 0)

    def test_events_filter_and_detail(self):
        events_res = self.client.get("/api/v1/events/?min_severity=3")
        self.assertEqual(events_res.status_code, 200)
        events = events_res.json()
        self.assertGreaterEqual(len(events), 1)

        detail = self.client.get(f"/api/v1/events/{events[0]['id']}")
        self.assertEqual(detail.status_code, 200)
        body = detail.json()
        self.assertIn("articles", body)
        self.assertIn("exposures", body)

        bad = self.client.get("/api/v1/events/not-a-uuid")
        self.assertEqual(bad.status_code, 404)

    def test_sentiment_endpoint(self):
        res = self.client.post(
            "/api/v1/events/sentiment",
            json={"text": "Sanctions and shipping disruption raise cost risk"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["label"], "negative")

    def test_report_generation_and_pdf(self):
        created = self.client.post("/api/v1/reports/?ticker=NVDA")
        self.assertEqual(created.status_code, 202)
        payload = created.json()

        report_id = payload.get("cached_report_id")
        if not report_id:
            job = self.client.get(f"/api/v1/jobs/{payload['job_id']}")
            self.assertEqual(job.status_code, 200)
            self.assertEqual(job.json()["status"], "succeeded")
            report_id = job.json()["result_ref_id"]

        report = self.client.get(f"/api/v1/reports/{report_id}")
        self.assertEqual(report.status_code, 200)
        self.assertTrue(report.json()["critic_passed"])
        self.assertGreater(len(report.json()["sources"]), 0)

        pdf = self.client.get(f"/api/v1/reports/{report_id}/pdf")
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(pdf.content.startswith(b"%PDF"))

    def test_chat_stream_sse(self):
        res = self.client.post(
            "/api/v1/chat/stream",
            json={"question": "How do events affect NVDA?"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("event: citation", res.text)
        self.assertIn("event: token", res.text)
        self.assertIn("event: done", res.text)


if __name__ == "__main__":
    unittest.main()
