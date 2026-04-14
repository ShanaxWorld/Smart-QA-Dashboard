"""
CheckoutPage — covers Step One (/checkout-step-one.html),
Step Two (/checkout-step-two.html), and Complete (/checkout-complete.html).
"""

from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class CheckoutPage(BasePage):
    # ── Step One locators ─────────────────────────────────────────────────────
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BTN = (By.ID, "continue")
    CANCEL_BTN = (By.ID, "cancel")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    # ── Step Two locators ─────────────────────────────────────────────────────
    SUMMARY_ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    SUMMARY_ITEM_PRICES = (By.CLASS_NAME, "inventory_item_price")
    SUBTOTAL_LABEL = (By.CLASS_NAME, "summary_subtotal_label")
    TAX_LABEL = (By.CLASS_NAME, "summary_tax_label")
    TOTAL_LABEL = (By.CLASS_NAME, "summary_total_label")
    FINISH_BTN = (By.ID, "finish")

    # ── Complete locators ─────────────────────────────────────────────────────
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    COMPLETE_TEXT = (By.CLASS_NAME, "complete-text")
    BACK_HOME_BTN = (By.ID, "back-to-products")

    # ── Step One ──────────────────────────────────────────────────────────────

    def is_on_step_one(self) -> bool:
        return self.wait_for_url_contains("checkout-step-one")

    def fill_customer_info(self, first: str, last: str, postal: str) -> None:
        self.type_text(self.FIRST_NAME, first)
        self.type_text(self.LAST_NAME, last)
        self.type_text(self.POSTAL_CODE, postal)

    def click_continue(self) -> None:
        self.click(self.CONTINUE_BTN)

    def click_cancel(self) -> None:
        self.click(self.CANCEL_BTN)

    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)

    def is_error_displayed(self) -> bool:
        return self.is_visible(self.ERROR_MESSAGE)

    # ── Step Two ──────────────────────────────────────────────────────────────

    def is_on_step_two(self) -> bool:
        return self.wait_for_url_contains("checkout-step-two")

    def get_summary_item_names(self):
        return [el.text.strip() for el in self.find_all(self.SUMMARY_ITEM_NAMES)]

    def get_subtotal(self) -> float:
        label = self.get_text(self.SUBTOTAL_LABEL)
        return float(label.split("$")[-1])

    def get_total(self) -> float:
        label = self.get_text(self.TOTAL_LABEL)
        return float(label.split("$")[-1])

    def click_finish(self) -> None:
        self.click(self.FINISH_BTN)

    # ── Complete ──────────────────────────────────────────────────────────────

    def is_order_complete(self) -> bool:
        return self.wait_for_url_contains("checkout-complete")

    def get_confirmation_header(self) -> str:
        return self.get_text(self.COMPLETE_HEADER)

    def go_back_home(self) -> None:
        self.click(self.BACK_HOME_BTN)
