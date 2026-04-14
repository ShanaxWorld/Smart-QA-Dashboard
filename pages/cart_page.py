"""
CartPage — /cart.html
"""

from typing import List
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class CartPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────
    PAGE_TITLE = (By.CLASS_NAME, "title")
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICES = (By.CLASS_NAME, "inventory_item_price")
    ITEM_QUANTITIES = (By.CLASS_NAME, "cart_quantity")
    REMOVE_BUTTONS = (By.CSS_SELECTOR, "[data-test^='remove']")
    CONTINUE_SHOPPING_BTN = (By.ID, "continue-shopping")
    CHECKOUT_BTN = (By.ID, "checkout")

    def is_on_cart_page(self) -> bool:
        return self.wait_for_url_contains("cart")

    def get_cart_item_names(self) -> List[str]:
        if not self.is_present(self.CART_ITEMS, timeout=5):
            return []
        return [el.text.strip() for el in self.find_all(self.ITEM_NAMES)]

    def get_cart_item_count(self) -> int:
        if not self.is_present(self.CART_ITEMS, timeout=5):
            return 0
        return len(self.find_all(self.CART_ITEMS))

    def get_cart_item_prices(self) -> List[float]:
        return [float(el.text.replace("$", "")) for el in self.find_all(self.ITEM_PRICES)]

    def remove_item_by_name(self, name: str) -> None:
        sanitized = name.lower().replace(" ", "-").replace("(", "").replace(")", "")
        self.click((By.ID, f"remove-{sanitized}"))

    def is_item_in_cart(self, name: str) -> bool:
        return name in self.get_cart_item_names()

    def continue_shopping(self) -> None:
        self.click(self.CONTINUE_SHOPPING_BTN)

    def proceed_to_checkout(self) -> None:
        self.click(self.CHECKOUT_BTN)
