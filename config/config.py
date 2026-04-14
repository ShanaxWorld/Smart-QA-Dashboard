"""
Central configuration module.
Values are read from environment variables with sensible defaults.
Copy .env.example to .env and adjust before running.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Target site ──────────────────────────────────────────────────────────
    BASE_URL: str = os.getenv("BASE_URL", "https://www.saucedemo.com")

    # ── Credentials (saucedemo.com demo accounts) ────────────────────────────
    VALID_USERNAME: str = os.getenv("VALID_USERNAME", "standard_user")
    VALID_PASSWORD: str = os.getenv("VALID_PASSWORD", "secret_sauce")
    LOCKED_USERNAME: str = os.getenv("LOCKED_USERNAME", "locked_out_user")
    INVALID_USERNAME: str = os.getenv("INVALID_USERNAME", "bad_user")
    INVALID_PASSWORD: str = os.getenv("INVALID_PASSWORD", "bad_pass")

    # ── Browser ───────────────────────────────────────────────────────────────
    BROWSER: str = os.getenv("BROWSER", "chrome").lower()
    HEADLESS: bool = os.getenv("HEADLESS", "false").lower() == "true"

    # ── Timeouts (seconds) ────────────────────────────────────────────────────
    IMPLICIT_WAIT: int = int(os.getenv("IMPLICIT_WAIT", "10"))
    EXPLICIT_WAIT: int = int(os.getenv("EXPLICIT_WAIT", "15"))
    PAGE_LOAD_TIMEOUT: int = int(os.getenv("PAGE_LOAD_TIMEOUT", "30"))

    # ── Paths ─────────────────────────────────────────────────────────────────
    ROOT_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SCREENSHOTS_DIR: str = os.path.join(ROOT_DIR, "screenshots")
    REPORTS_DIR: str = os.path.join(ROOT_DIR, "reports")
    BUGS_FILE: str = os.path.join(ROOT_DIR, "data", "bugs.json")

    # ── Dashboard ─────────────────────────────────────────────────────────────
    DASHBOARD_HOST: str = os.getenv("DASHBOARD_HOST", "127.0.0.1")
    DASHBOARD_PORT: int = int(os.getenv("DASHBOARD_PORT", "5000"))
    DASHBOARD_DEBUG: bool = os.getenv("DASHBOARD_DEBUG", "false").lower() == "true"
