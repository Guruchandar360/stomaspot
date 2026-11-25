import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from app import analyzer
from app.main import app, BatchCreateRequest


class ModelDeploymentTests(unittest.TestCase):
    def test_final_checkpoint_identity(self):
        info = analyzer.model_info()
        self.assertEqual(info["architecture"], "YOLO11s-seg")
        self.assertEqual(info["checkpoint_sha256"], analyzer.EXPECTED_MODEL_SHA256)

    def test_default_batch_settings(self):
        request = BatchCreateRequest(expected_files=1)
        self.assertEqual(request.confidence, 0.4)
        self.assertEqual(request.iou, 0.7)

    def test_health_reports_actual_model_and_defaults(self):
        response = TestClient(app).get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["model"]["architecture"], "YOLO11s-seg")
        self.assertEqual(data["defaults"]["confidence"], 0.4)
        self.assertEqual(data["defaults"]["iou"], 0.7)
        self.assertFalse(data["defaults"]["rect"])

    def test_missing_checkpoint_fails_explicitly(self):
        analyzer.model_info.cache_clear()
        try:
            with patch.object(analyzer, "MODEL_PATH", Path("missing-final-checkpoint.pt")):
                with self.assertRaisesRegex(RuntimeError, "missing"):
                    analyzer.model_info()
        finally:
            analyzer.model_info.cache_clear()


if __name__ == "__main__":
    unittest.main()
