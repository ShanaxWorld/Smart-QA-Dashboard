"""
ReportParser — reads the pytest-html report (or a JSON results file written
by conftest.py) and produces a structured summary dict consumed by the
Flask dashboard.
"""

import json
import logging
import os
import re
from typing import Optional

from config.config import Config

logger = logging.getLogger(__name__)

RESULTS_JSON = os.path.join(Config.REPORTS_DIR, "results.json")


class ReportParser:
    """Reads test results from the JSON sidecar file written by conftest.py."""

    def __init__(self, results_path: str = RESULTS_JSON) -> None:
        self.results_path = results_path

    def get_results(self) -> Optional[dict]:
        if not os.path.exists(self.results_path):
            logger.warning("Results file not found: %s", self.results_path)
            return None

        try:
            with open(self.results_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed to parse results file: %s", exc)
            return None

    def get_summary(self) -> dict:
        """Returns a dashboard-ready summary dict."""
        data = self.get_results()
        if not data:
            return {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "error": 0,
                "skipped": 0,
                "pass_rate": 0,
                "duration": 0,
                "last_run": "N/A",
                "tests": [],
                "by_marker": {},
            }

        tests = data.get("tests", [])
        passed = sum(1 for t in tests if t["outcome"] == "passed")
        failed = sum(1 for t in tests if t["outcome"] == "failed")
        error = sum(1 for t in tests if t["outcome"] == "error")
        skipped = sum(1 for t in tests if t["outcome"] == "skipped")
        total = len(tests)

        by_marker: dict[str, dict] = {}
        for t in tests:
            for marker in t.get("markers", []):
                if marker not in by_marker:
                    by_marker[marker] = {"passed": 0, "failed": 0, "total": 0}
                by_marker[marker]["total"] += 1
                if t["outcome"] == "passed":
                    by_marker[marker]["passed"] += 1
                elif t["outcome"] in ("failed", "error"):
                    by_marker[marker]["failed"] += 1

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "error": error,
            "skipped": skipped,
            "pass_rate": round(passed / total * 100, 1) if total else 0,
            "duration": data.get("duration", 0),
            "last_run": data.get("created_at", "N/A"),
            "tests": tests,
            "by_marker": by_marker,
        }
