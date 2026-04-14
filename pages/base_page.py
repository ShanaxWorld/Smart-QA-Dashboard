"""
BasePage — inherited by every page object.
Wraps common Selenium interactions with explicit waits and
automatic screenshot-on-error for unexpected exceptions.
"""

import logging
from typing import List

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from config.config import Config

logger = logging.getLogger(__name__)


class BasePage:
    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)
        self.base_url = Config.BASE_URL

    # ── Navigation ────────────────────────────────────────────────────────────

    def open(self, path: str = "") -> None:
        url = f"{self.base_url}/{path}".rstrip("/")
        logger.info("Navigating to %s", url)
        self.driver.get(url)

    def get_current_url(self) -> str:
        return self.driver.current_url

    def get_title(self) -> str:
        return self.driver.title

    # ── Element helpers ───────────────────────────────────────────────────────

    def find(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_all(self, locator: tuple) -> List[WebElement]:
        self.wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def click(self, locator: tuple) -> None:
        element = self.wait.until(EC.element_to_be_clickable(locator))
        logger.debug("Clicking %s", locator)
        element.click()

    def type_text(self, locator: tuple, text: str, clear: bool = True) -> None:
        element = self.wait.until(EC.visibility_of_element_located(locator))
        if clear:
            element.clear()
        logger.debug("Typing '%s' into %s", text, locator)
        element.send_keys(text)

    def get_text(self, locator: tuple) -> str:
        return self.find(locator).text.strip()

    def is_visible(self, locator: tuple, timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def is_present(self, locator: tuple, timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def wait_for_url_contains(self, fragment: str) -> bool:
        try:
            return self.wait.until(EC.url_contains(fragment))
        except TimeoutException:
            logger.warning("URL did not contain '%s' within timeout", fragment)
            return False

    def wait_for_url_not_contains(self, fragment: str) -> bool:
        try:
            return self.wait.until(lambda d: fragment not in d.current_url)
        except TimeoutException:
            logger.warning("URL still contained '%s' after timeout", fragment)
            return False

    def scroll_into_view(self, locator: tuple) -> None:
        element = self.find(locator)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
