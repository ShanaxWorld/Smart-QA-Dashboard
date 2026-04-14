"""
ScreenshotHelper — captures and organises failure screenshots.

Usage (in conftest.py hook):
    from utils.screenshot_helper import ScreenshotHelper
    ScreenshotHelper.capture(driver, request.node.name)
"""

import logging
import os
from datetime import datetime

from selenium.webdriver.remote.webdriver import WebDriver

from config.config import Config

logger = logging.getLogger(__name__)


class ScreenshotHelper:
    @staticmethod
    def capture(driver: WebDriver, test_name: str) -> str | None:
        """
        Takes a full-page screenshot and saves it to the screenshots directory.

        Returns:
            Absolute path to the saved file, or None if capture failed.
        """
        os.makedirs(Config.SCREENSHOTS_DIR, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in test_name)
        filename = f"{safe_name}_{timestamp}.png"
        filepath = os.path.join(Config.SCREENSHOTS_DIR, filename)

        try:
            driver.save_screenshot(filepath)
            logger.info("Screenshot saved: %s", filepath)
            return filepath
        except Exception as exc:
            logger.error("Failed to capture screenshot: %s", exc)
            return None

    @staticmethod
    def list_screenshots() -> list[dict]:
        """Return metadata for all screenshots in the screenshots directory."""
        result = []
        if not os.path.isdir(Config.SCREENSHOTS_DIR):
            return result

        for fname in sorted(os.listdir(Config.SCREENSHOTS_DIR)):
            if fname.endswith(".png"):
                fpath = os.path.join(Config.SCREENSHOTS_DIR, fname)
                result.append(
                    {
                        "filename": fname,
                        "path": fpath,
                        "size_kb": round(os.path.getsize(fpath) / 1024, 1),
                        "modified": datetime.fromtimestamp(
                            os.path.getmtime(fpath)
                        ).strftime("%Y-%m-%d %H:%M:%S"),
                    }
                )
        return result
