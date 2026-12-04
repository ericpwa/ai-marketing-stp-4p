"""Offline model-routing guard. No Streamlit import, SDK call, API key, or network."""
from pathlib import Path
import unittest

SOURCE = (Path(__file__).resolve().parent / "app.py").read_text(encoding="utf-8")


class SupportedModelRoutingTests(unittest.TestCase):
    def test_default_and_fallback_are_current_supported_models(self):
        self.assertIn('"model_name": "gemini-3.8-flash"', SOURCE)
        self.assertIn(
            '"available_models": ["gemini-3.8-flash", "gemini-3.5-flash-lite"]',
            SOURCE,
        )
        self.assertGreaterEqual(SOURCE.count('"gemini-3.8-flash"'), 3)
        self.assertGreaterEqual(SOURCE.count('"gemini-3.5-flash-lite"'), 3)
        self.assertNotIn("支援最新 gemini-2.0 / 2.5 / 1.5 系列", SOURCE)

    def test_retired_routes_are_absent(self):
        for model in (
            "gemini-1.5-flash",
            "gemini-1.5-pro",
            "gemini-2.0-flash",
            "gemini-2.5-flash",
            "gemini-flash",
        ):
            with self.subTest(model=model):
                self.assertNotIn(f'"{model}"', SOURCE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
