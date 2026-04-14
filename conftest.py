"""
conftest.py — shared fixtures and hooks for the entire test suite.

Fixtures provided:
    driver              — fresh WebDriver per test (function scope)
    authenticated_driver— WebDriver already logged in (function scope)
    log_test            — logger bound to the current test name

Hooks:
    pytest_runtest_makereport — captures screenshot on failure
    pytest_sessionfinish      — writes reports/results.json sidecar
"""

import json
import logging
import os
from datetime import datetime
from typing import Generator

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from config.config import Config
from pages.login_page import LoginPage
from utils.screenshot_helper import ScreenshotHelper

logger = logging.getLogger(__name__)

# ── Driver factory ─────────────────────────────────────────────────────────────
# Selenium 4.6+ ships selenium-manager which auto-downloads the correct
# ChromeDriver/GeckoDriver for the installed browser — no webdriver-manager needed.


def _build_chrome_driver() -> webdriver.Chrome:
    options = ChromeOptions()
    if Config.HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-extensions")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    # No Service/path needed — selenium-manager resolves the driver automatically
    return webdriver.Chrome(options=options)


def _build_firefox_driver() -> webdriver.Firefox:
    options = FirefoxOptions()
    if Config.HEADLESS:
        options.add_argument("--headless")
    return webdriver.Firefox(options=options)


def _create_driver() -> webdriver.Remote:
    browser = Config.BROWSER
    if browser == "firefox":
        driver = _build_firefox_driver()
    else:
        driver = _build_chrome_driver()

    driver.implicitly_wait(Config.IMPLICIT_WAIT)
    driver.set_page_load_timeout(Config.PAGE_LOAD_TIMEOUT)
    driver.maximize_window()
    return driver


# ── Fixtures ───────────────────────────────────────────────────────────────────


@pytest.fixture(scope="function")
def driver() -> Generator:
    """Provides a fresh, clean WebDriver for each test."""
    d = _create_driver()
    yield d
    d.quit()


@pytest.fixture(scope="function")
def authenticated_driver(driver) -> webdriver.Remote:
    """Provides a WebDriver already logged into saucedemo.com."""
    login = LoginPage(driver)
    login.open_login_page()
    login.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)
    return driver


@pytest.fixture(scope="function")
def log_test(request) -> logging.Logger:
    """Returns a logger pre-labelled with the current test name."""
    test_logger = logging.getLogger(request.node.name)
    test_logger.info("▶  Starting: %s", request.node.name)
    yield test_logger
    test_logger.info("■  Finished: %s", request.node.name)


# ── Failure screenshot hook ────────────────────────────────────────────────────


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver") or item.funcargs.get("authenticated_driver")
        if driver:
            path = ScreenshotHelper.capture(driver, item.name)
            if path:
                # Attach to pytest-html report
                extras = getattr(report, "extras", [])
                try:
                    from pytest_html import extras as html_extras
                    extras.append(html_extras.image(path))
                    report.extras = extras
                except ImportError:
                    pass


# ── Results JSON sidecar ───────────────────────────────────────────────────────


_RESULTS: list[dict] = []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    yield


def pytest_runtest_logreport(report):
    """Collect per-test outcome into the in-memory results list."""
    if report.when != "call":
        return

    markers = [m.name for m in item_markers(report)]
    _RESULTS.append(
        {
            "nodeid": report.nodeid,
            "outcome": report.outcome,
            "duration": round(report.duration, 3),
            "markers": markers,
            "longrepr": str(report.longrepr) if report.failed else None,
        }
    )


def item_markers(report) -> list:
    """Safely extract marker names; returns [] if unavailable."""
    try:
        # pytest stores the Item on the report only in recent versions
        return list(report.item.iter_markers())
    except AttributeError:
        return []


def pytest_sessionfinish(session, exitstatus):
    """Write results/results.json after the whole suite finishes."""
    os.makedirs(Config.REPORTS_DIR, exist_ok=True)
    results_path = os.path.join(Config.REPORTS_DIR, "results.json")

    payload = {
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "exit_status": exitstatus,
        "duration": round(
            sum(t.get("duration", 0) for t in _RESULTS), 2
        ),
        "tests": _RESULTS,
    }

    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    logger.info("Results written to %s", results_path)
