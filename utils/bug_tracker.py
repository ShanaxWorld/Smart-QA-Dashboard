"""
BugTracker — JSON-backed bug tracking system.

Schema per bug entry:
{
    "id": "BUG-001",
    "title": "...",
    "description": "...",
    "steps_to_reproduce": ["Step 1", "Step 2", ...],
    "severity": "critical" | "high" | "medium" | "low",
    "status": "open" | "in_progress" | "resolved" | "closed",
    "test_case": "TC_LOGIN_002",
    "reported_by": "automation",
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-01-15T10:30:00",
    "screenshot": "path/to/screenshot.png"  # optional
}

CLI usage:
    python -m utils.bug_tracker list
    python -m utils.bug_tracker add
    python -m utils.bug_tracker update BUG-001 resolved
    python -m utils.bug_tracker show BUG-001
"""

import json
import logging
import os
import sys
from datetime import datetime
from typing import Optional

from config.config import Config

logger = logging.getLogger(__name__)

SEVERITY_LEVELS = ("critical", "high", "medium", "low")
STATUS_VALUES = ("open", "in_progress", "resolved", "closed")


class BugTracker:
    def __init__(self, filepath: str = Config.BUGS_FILE) -> None:
        self.filepath = filepath
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        if not os.path.exists(filepath):
            self._write([])

    # ── Private helpers ───────────────────────────────────────────────────────

    def _read(self) -> list[dict]:
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write(self, bugs: list[dict]) -> None:
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(bugs, f, indent=2, ensure_ascii=False)

    def _next_id(self, bugs: list[dict]) -> str:
        if not bugs:
            return "BUG-001"
        last = max(int(b["id"].split("-")[1]) for b in bugs)
        return f"BUG-{last + 1:03d}"

    def _now(self) -> str:
        return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    # ── Public API ────────────────────────────────────────────────────────────

    def log_bug(
        self,
        title: str,
        description: str,
        steps_to_reproduce: list[str],
        severity: str = "medium",
        test_case: str = "",
        reported_by: str = "automation",
        screenshot: Optional[str] = None,
    ) -> dict:
        """Create and persist a new bug. Returns the created bug dict."""
        if severity not in SEVERITY_LEVELS:
            raise ValueError(f"severity must be one of {SEVERITY_LEVELS}")

        bugs = self._read()
        bug = {
            "id": self._next_id(bugs),
            "title": title,
            "description": description,
            "steps_to_reproduce": steps_to_reproduce,
            "severity": severity,
            "status": "open",
            "test_case": test_case,
            "reported_by": reported_by,
            "created_at": self._now(),
            "updated_at": self._now(),
            "screenshot": screenshot,
        }
        bugs.append(bug)
        self._write(bugs)
        logger.info("Bug logged: %s — %s", bug["id"], title)
        return bug

    def update_status(self, bug_id: str, status: str) -> Optional[dict]:
        """Update the status of an existing bug. Returns updated bug or None."""
        if status not in STATUS_VALUES:
            raise ValueError(f"status must be one of {STATUS_VALUES}")

        bugs = self._read()
        for bug in bugs:
            if bug["id"] == bug_id:
                bug["status"] = status
                bug["updated_at"] = self._now()
                self._write(bugs)
                logger.info("Bug %s status → %s", bug_id, status)
                return bug
        logger.warning("Bug %s not found", bug_id)
        return None

    def get_bug(self, bug_id: str) -> Optional[dict]:
        return next((b for b in self._read() if b["id"] == bug_id), None)

    def get_all_bugs(self) -> list[dict]:
        return self._read()

    def get_bugs_by_status(self, status: str) -> list[dict]:
        return [b for b in self._read() if b["status"] == status]

    def get_bugs_by_severity(self, severity: str) -> list[dict]:
        return [b for b in self._read() if b["severity"] == severity]

    def get_summary(self) -> dict:
        bugs = self._read()
        return {
            "total": len(bugs),
            "by_status": {s: sum(1 for b in bugs if b["status"] == s) for s in STATUS_VALUES},
            "by_severity": {s: sum(1 for b in bugs if b["severity"] == s) for s in SEVERITY_LEVELS},
        }


# ── CLI entry point ────────────────────────────────────────────────────────────

def _cli() -> None:
    tracker = BugTracker()

    if len(sys.argv) < 2:
        print("Usage: python -m utils.bug_tracker [list|add|update|show|summary]")
        sys.exit(1)

    cmd = sys.argv[1].lower()

    if cmd == "list":
        bugs = tracker.get_all_bugs()
        if not bugs:
            print("No bugs logged.")
            return
        print(f"\n{'ID':<10} {'Severity':<10} {'Status':<12} {'Title'}")
        print("-" * 70)
        for b in bugs:
            print(f"{b['id']:<10} {b['severity']:<10} {b['status']:<12} {b['title']}")

    elif cmd == "summary":
        s = tracker.get_summary()
        print(f"\nTotal bugs: {s['total']}")
        print("By status:", s["by_status"])
        print("By severity:", s["by_severity"])

    elif cmd == "show":
        if len(sys.argv) < 3:
            print("Usage: python -m utils.bug_tracker show <BUG-ID>")
            sys.exit(1)
        bug = tracker.get_bug(sys.argv[2])
        if bug:
            print(json.dumps(bug, indent=2))
        else:
            print(f"Bug {sys.argv[2]} not found.")

    elif cmd == "update":
        if len(sys.argv) < 4:
            print("Usage: python -m utils.bug_tracker update <BUG-ID> <status>")
            sys.exit(1)
        result = tracker.update_status(sys.argv[2], sys.argv[3])
        if result:
            print(f"Updated {result['id']} → {result['status']}")

    elif cmd == "add":
        print("=== Log a new bug ===")
        title = input("Title: ").strip()
        description = input("Description: ").strip()
        print("Steps to reproduce (enter blank line to finish):")
        steps = []
        while True:
            step = input(f"  Step {len(steps)+1}: ").strip()
            if not step:
                break
            steps.append(step)
        severity = input(f"Severity {SEVERITY_LEVELS}: ").strip() or "medium"
        test_case = input("Test case ID (optional): ").strip()

        bug = tracker.log_bug(
            title=title,
            description=description,
            steps_to_reproduce=steps,
            severity=severity,
            test_case=test_case,
        )
        print(f"\nBug logged: {bug['id']} — {bug['title']}")

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    _cli()
