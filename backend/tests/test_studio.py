import io
import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.agents.rag_folder import delete_document


class TestAIStudio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_ctx = TestClient(app)
        cls.client = cls.client_ctx.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_ctx.__exit__(None, None, None)

    def tearDown(self):
        for fname in ("studio_test_note.md", "uploaded_brief.txt", "evil.txt"):
            try:
                delete_document(fname)
            except Exception:
                pass

    def test_rag_note_save_list_search_and_delete(self):
        bad_ext = self.client.post(
            "/api/v1/studio/rag/notes",
            json={"filename": "script.exe", "content": "not allowed"},
        )
        self.assertEqual(bad_ext.status_code, 400)

        saved = self.client.post(
            "/api/v1/studio/rag/notes",
            json={
                "filename": "studio_test_note.md",
                "content": "Taiwan semiconductor packaging capacity remains a critical bottleneck for AI accelerators.",
            },
        )
        self.assertEqual(saved.status_code, 201)
        self.assertEqual(saved.json()["filename"], "studio_test_note.md")

        listing = self.client.get("/api/v1/studio/rag/files")
        self.assertEqual(listing.status_code, 200)
        names = [f["filename"] for f in listing.json()["files"]]
        self.assertIn("studio_test_note.md", names)

        hits = self.client.post(
            "/api/v1/studio/rag/search",
            json={"query": "Taiwan semiconductor bottleneck", "top_k": 3},
        )
        self.assertEqual(hits.status_code, 200)
        results = hits.json()["results"]
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0]["citation_key"], "R1")
        self.assertEqual(results[0]["filename"], "studio_test_note.md")

        deleted = self.client.delete("/api/v1/studio/rag/files/studio_test_note.md")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(
            self.client.delete("/api/v1/studio/rag/files/studio_test_note.md").status_code,
            404,
        )

    def test_rag_upload_and_path_traversal_sanitized(self):
        res = self.client.post(
            "/api/v1/studio/rag/upload",
            files={"file": ("../../evil.txt", io.BytesIO(b"safe content inside rag folder"), "text/plain")},
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["filename"], "evil.txt")

    def test_generate_article_report_and_pdf(self):
        self.client.post(
            "/api/v1/studio/rag/notes",
            json={
                "filename": "uploaded_brief.txt",
                "content": "Shipping diversions through Red Sea raised electronics freight costs by 18 percent.",
            },
        )

        self.assertEqual(
            self.client.post("/api/v1/studio/generate", json={"prompt": "   "}).status_code,
            400,
        )
        gen = self.client.post(
            "/api/v1/studio/generate",
            json={"prompt": "What happened to Red Sea electronics freight costs?"},
        )
        self.assertEqual(gen.status_code, 200)
        self.assertIn("[R1]", gen.json()["answer"])

        article = self.client.post(
            "/api/v1/studio/article",
            json={"topic": "Red Sea shipping costs", "ticker": "NVDA"},
        )
        self.assertEqual(article.status_code, 200)
        self.assertIn("## Overview", article.json()["markdown"])
        self.assertIn("[R1]", article.json()["markdown"])

        report = self.client.post(
            "/api/v1/studio/report",
            json={"title": "Red Sea shipping risk", "ticker": "AAPL"},
        )
        self.assertEqual(report.status_code, 200)
        self.assertIn("GeoLens Studio Report", report.json()["title"])

        self.assertEqual(
            self.client.post("/api/v1/studio/pdf", json={"title": "", "markdown": "x"}).status_code,
            400,
        )
        pdf = self.client.post(
            "/api/v1/studio/pdf",
            json={"title": report.json()["title"], "markdown": report.json()["markdown"]},
        )
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(pdf.content.startswith(b"%PDF"))

    def test_graph_maker_modes(self):
        exp = self.client.post(
            "/api/v1/studio/graph",
            json={"mode": "exposures", "ticker": "NVDA", "chart_type": "bar"},
        )
        self.assertEqual(exp.status_code, 200)
        self.assertEqual(exp.json()["chart_type"], "bar")
        self.assertGreater(len(exp.json()["data"]), 0)

        px = self.client.post(
            "/api/v1/studio/graph",
            json={"mode": "prices", "ticker": "NVDA", "chart_type": "line"},
        )
        self.assertEqual(px.status_code, 200)
        self.assertEqual(px.json()["chart_type"], "line")
        self.assertGreater(len(px.json()["data"]), 0)

        sev = self.client.post(
            "/api/v1/studio/graph",
            json={"mode": "events_severity", "chart_type": "bar"},
        )
        self.assertEqual(sev.status_code, 200)
        self.assertGreater(len(sev.json()["data"]), 0)

        missing = self.client.post(
            "/api/v1/studio/graph",
            json={"mode": "prices", "ticker": "ZZZZ"},
        )
        self.assertEqual(missing.status_code, 404)

    def test_mindmap_maker_structure_and_mermaid(self):
        self.client.post(
            "/api/v1/studio/rag/notes",
            json={
                "filename": "studio_test_note.md",
                "content": "Semiconductor foundry diversification plans for Europe and North America.",
            },
        )
        res = self.client.post(
            "/api/v1/studio/mindmap",
            json={"topic": "Semiconductor supply chain", "ticker": "NVDA"},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertTrue(body["mermaid"].startswith("mindmap"))
        labels = [b["label"] for b in body["branches"]]
        self.assertIn("Company (NVDA)", labels)
        self.assertIn("RAG Sources", labels)


if __name__ == "__main__":
    unittest.main()
