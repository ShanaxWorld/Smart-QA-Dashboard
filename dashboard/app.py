"""
Dashboard — Flask application that visualises test results and logged bugs.

Run:
    python dashboard/app.py
    # or from project root:
    flask --app dashboard/app run
"""

import os
import sys

# Allow imports from project root regardless of invocation path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, jsonify, render_template, request

from config.config import Config
from utils.bug_tracker import BugTracker, SEVERITY_LEVELS, STATUS_VALUES
from utils.report_parser import ReportParser

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["JSON_SORT_KEYS"] = False

tracker = BugTracker()
parser = ReportParser()


# ── Page routes ────────────────────────────────────────────────────────────────


@app.route("/")
def index():
    test_summary = parser.get_summary()
    bug_summary = tracker.get_summary()
    recent_bugs = sorted(
        tracker.get_all_bugs(), key=lambda b: b["created_at"], reverse=True
    )[:10]
    recent_tests = (test_summary.get("tests") or [])[-10:]

    return render_template(
        "index.html",
        test_summary=test_summary,
        bug_summary=bug_summary,
        recent_bugs=recent_bugs,
        recent_tests=recent_tests,
        severity_levels=SEVERITY_LEVELS,
        status_values=STATUS_VALUES,
    )


# ── API routes (consumed by Chart.js) ─────────────────────────────────────────


@app.route("/api/tests")
def api_tests():
    return jsonify(parser.get_summary())


@app.route("/api/bugs")
def api_bugs():
    status = request.args.get("status")
    severity = request.args.get("severity")

    bugs = tracker.get_all_bugs()
    if status:
        bugs = [b for b in bugs if b["status"] == status]
    if severity:
        bugs = [b for b in bugs if b["severity"] == severity]
    return jsonify(bugs)


@app.route("/api/bugs/summary")
def api_bug_summary():
    return jsonify(tracker.get_summary())


@app.route("/api/bugs/<bug_id>", methods=["GET"])
def api_get_bug(bug_id):
    bug = tracker.get_bug(bug_id)
    if bug:
        return jsonify(bug)
    return jsonify({"error": "Not found"}), 404


@app.route("/api/bugs/<bug_id>/status", methods=["PATCH"])
def api_update_bug_status(bug_id):
    data = request.get_json(force=True)
    new_status = data.get("status")
    if not new_status:
        return jsonify({"error": "status field required"}), 400
    result = tracker.update_status(bug_id, new_status)
    if result:
        return jsonify(result)
    return jsonify({"error": "Bug not found"}), 404


if __name__ == "__main__":
    app.run(
        host=Config.DASHBOARD_HOST,
        port=Config.DASHBOARD_PORT,
        debug=Config.DASHBOARD_DEBUG,
    )
