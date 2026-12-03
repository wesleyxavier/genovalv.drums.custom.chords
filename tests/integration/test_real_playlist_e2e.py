import os
import unittest
from pathlib import Path

from django.core.management import call_command
from rest_framework.test import APITestCase

DEFAULT_PLAYLIST_URL = "https://youtube.com/playlist?list=PLDCA7NMbVgr8&si=8zr4eGAYWUZndJvH"


@unittest.skipUnless(
    os.environ.get("RUN_REAL_E2E") == "1",
    "Teste E2E real desabilitado por padrão. Use RUN_REAL_E2E=1 para executar.",
)
class TestRealPlaylistE2E(APITestCase):
    def test_real_playlist_end_to_end(self):
        playlist_url = os.environ.get("TEST_PLAYLIST_URL", DEFAULT_PLAYLIST_URL)
        llm_model = os.environ.get("TEST_LLM_MODEL", "qwen3.6")

        res = self.client.post(
            "/api/jobs/",
            {"playlist": playlist_url, "llm_model": llm_model, "lang": "pt"},
            format="json",
        )
        self.assertEqual(res.status_code, 202, res.data)
        job_id = res.data["job_id"]

        call_command("runworker", once=True)

        detail = self.client.get(f"/api/jobs/{job_id}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["status"], "COMPLETED", detail.data.get("error_message"))

        tracks = detail.data.get("tracks") or []
        self.assertGreater(len(tracks), 0)

        for track in tracks:
            self.assertEqual(track["status"], "COMPLETED")
            for artifact in ("cifra", "drums", "no_drums"):
                dl = self.client.get(f"/api/tracks/{track['id']}/download/{artifact}/")
                self.assertEqual(dl.status_code, 200)
                content = b"".join(dl.streaming_content)
                dl.close()
                self.assertGreater(len(content), 0, f"Artefato vazio: {artifact}")
