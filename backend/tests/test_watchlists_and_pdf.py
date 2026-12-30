import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.utils.pdf import markdown_to_pdf_bytes


class TestWatchlistsAndPDF(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_ctx = TestClient(app)
        cls.client = cls.client_ctx.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_ctx.__exit__(None, None, None)

    def test_pdf_escapes_special_characters_and_markdown(self):
        md = (
            "# AT&T & Oil <Brief>\n"
            "## Key Ratios\n"
            "### Details\n"
            "- **R&D spend:** P/E < 20 and growth > 10%\n"
            "---\n"
            "Plain summary line.\n"
        )
        pdf_bytes = markdown_to_pdf_bytes("R&D <Test> Report", md)
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))
        self.assertGreater(len(pdf_bytes), 500)

    def test_watchlist_full_lifecycle(self):
        # Empty name rejected
        bad_create = self.client.post("/api/v1/watchlists/", json={"name": "   "})
        self.assertEqual(bad_create.status_code, 400)

        # Create watchlist
        created = self.client.post("/api/v1/watchlists/", json={"name": "Smoke Test List"})
        self.assertEqual(created.status_code, 201)
        wl_id = created.json()["id"]

        try:
            # Add NVDA
            add1 = self.client.post(f"/api/v1/watchlists/{wl_id}/items", json={"ticker": "nvda"})
            self.assertEqual(add1.status_code, 201)
            self.assertFalse(add1.json()["already_exists"])

            # Duplicate add should not crash with 500
            add_dup = self.client.post(f"/api/v1/watchlists/{wl_id}/items", json={"ticker": "NVDA"})
            self.assertEqual(add_dup.status_code, 201)
            self.assertTrue(add_dup.json()["already_exists"])

            # List items
            items = self.client.get(f"/api/v1/watchlists/{wl_id}/items")
            self.assertEqual(items.status_code, 200)
            self.assertEqual([i["ticker"] for i in items.json()], ["NVDA"])

            # Unknown ticker returns 404
            bad_ticker = self.client.post(f"/api/v1/watchlists/{wl_id}/items", json={"ticker": "ZZZZ"})
            self.assertEqual(bad_ticker.status_code, 404)

            # Remove item
            removed = self.client.delete(f"/api/v1/watchlists/{wl_id}/items/NVDA")
            self.assertEqual(removed.status_code, 200)
            self.assertTrue(removed.json()["removed"])

            # Removing again returns 404
            removed_again = self.client.delete(f"/api/v1/watchlists/{wl_id}/items/NVDA")
            self.assertEqual(removed_again.status_code, 404)
        finally:
            deleted = self.client.delete(f"/api/v1/watchlists/{wl_id}")
            self.assertEqual(deleted.status_code, 200)

    def test_watchlist_invalid_and_missing_ids_return_404(self):
        self.assertEqual(self.client.get("/api/v1/watchlists/not-a-uuid/items").status_code, 404)
        self.assertEqual(
            self.client.get("/api/v1/watchlists/00000000-0000-0000-0000-999999999999/items").status_code,
            404,
        )
        self.assertEqual(
            self.client.post("/api/v1/watchlists/not-a-uuid/items", json={"ticker": "NVDA"}).status_code,
            404,
        )

    def test_company_prices_and_404(self):
        res = self.client.get("/api/v1/companies/NVDA/prices?days=30")
        self.assertEqual(res.status_code, 200)
        self.assertGreater(len(res.json()), 0)
        self.assertIn("adj_close", res.json()[0])

        self.assertEqual(self.client.get("/api/v1/companies/INVALIDTICKER/prices").status_code, 404)

    def test_reports_listing_refresh_and_error_cases(self):
        # Unknown ticker returns 404
        self.assertEqual(self.client.post("/api/v1/reports/?ticker=INVALID").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/jobs/not-a-uuid").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/reports/not-a-uuid").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/reports/not-a-uuid/pdf").status_code, 404)

        # Force refresh creates a fresh report via swarm
        refreshed = self.client.post("/api/v1/reports/?ticker=NVDA&force_refresh=true")
        self.assertEqual(refreshed.status_code, 202)
        job_id = refreshed.json()["job_id"]
        self.assertIsNotNone(job_id)
        job = self.client.get(f"/api/v1/jobs/{job_id}")
        self.assertEqual(job.status_code, 200)
        self.assertEqual(job.json()["status"], "succeeded")

        # Listing includes NVDA with swarm version
        listing = self.client.get("/api/v1/reports/")
        self.assertEqual(listing.status_code, 200)
        nvda_reports = [r for r in listing.json() if r["ticker"] == "NVDA"]
        self.assertGreaterEqual(len(nvda_reports), 1)
        self.assertEqual(nvda_reports[0]["model_version"], "geolens-swarm-v1")

    def test_chat_general_question_returns_event_citations(self):
        res = self.client.post(
            "/api/v1/chat/stream",
            json={"question": "What are the biggest global risks right now?"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("event: citation", res.text)
        self.assertIn("event: done", res.text)


if __name__ == "__main__":
    unittest.main()
