"""
ProductsPage — the main inventory page after login.
Handles product listing, sorting, and adding items to cart.
"""

from typing import List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from pages.base_page import BasePage


class ProductsPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────
    PAGE_TITLE = (By.CLASS_NAME, "title")
    PRODUCT_ITEMS = (By.CLASS_NAME, "inventory_item")
    PRODUCT_NAMES = (By.CLASS_NAME, "inventory_item_name")
    PRODUCT_PRICES = (By.CLASS_NAME, "inventory_item_price")
    SORT_DROPDOWN = (By.CLASS_NAME, "product_sort_container")
    CART_ICON = (By.CLASS_NAME, "shopping_cart_link")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    SIDEBAR_WRAP = (By.CLASS_NAME, "bm-menu-wrap")
    BURGER_MENU = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")

    def get_page_title(self) -> str:
        return self.get_text(self.PAGE_TITLE)

    def is_on_products_page(self) -> bool:
        return self.is_visible(self.PAGE_TITLE) and "inventory" in self.get_current_url()

    # ── Product helpers ───────────────────────────────────────────────────────

    def get_all_product_names(self) -> List[str]:
        elements = self.find_all(self.PRODUCT_NAMES)
        return [el.text.strip() for el in elements]

    def get_all_product_prices(self) -> List[float]:
        elements = self.find_all(self.PRODUCT_PRICES)
        return [float(el.text.replace("$", "")) for el in elements]

    def get_product_count(self) -> int:
        return len(self.find_all(self.PRODUCT_ITEMS))

    def search_product(self, name: str) -> bool:
        """Returns True if the product name is found in the listing."""
        names = self.get_all_product_names()
        return any(name.lower() in n.lower() for n in names)

    def click_product_by_name(self, name: str) -> None:
        locator = (By.XPATH, f"//div[text()='{name}']")
        self.click(locator)

    # ── Sorting ───────────────────────────────────────────────────────────────

    def sort_by(self, option: str) -> None:
        """
        option values: 'az', 'za', 'lohi', 'hilo'
        """
        select = Select(self.find(self.SORT_DROPDOWN))
        select.select_by_value(option)

    # ── Cart actions ──────────────────────────────────────────────────────────

    def add_product_to_cart(self, product_name: str) -> None:
        """Click the Add-to-cart button for a named product."""
        sanitized = product_name.lower().replace(" ", "-").replace("(", "").replace(")", "")
        button_id = f"add-to-cart-{sanitized}"
        self.click((By.ID, button_id))

    def remove_product_from_cart(self, product_name: str) -> None:
        sanitized = product_name.lower().replace(" ", "-").replace("(", "").replace(")", "")
        button_id = f"remove-{sanitized}"
        self.click((By.ID, button_id))

    def get_cart_badge_count(self) -> int:
        if self.is_visible(self.CART_BADGE, timeout=3):
            return int(self.get_text(self.CART_BADGE))
        return 0

    def go_to_cart(self) -> None:
        self.click(self.CART_ICON)

    # ── Navigation ────────────────────────────────────────────────────────────

    def logout(self) -> None:
        self.click(self.BURGER_MENU)
        # Wait for the sidebar slide-in animation to complete:
        # saucedemo sets aria-hidden="false" on bm-menu-wrap once open
        self.wait.until(
            lambda d: d.find_element(*self.SIDEBAR_WRAP).get_attribute("aria-hidden") == "false"
        )
        # Use JS click to bypass any residual overlay from the animation
        logout_el = self.find(self.LOGOUT_LINK)
        self.driver.execute_script("arguments[0].click();", logout_el)
