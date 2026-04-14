"""
Test suite: Shopping cart
Target: https://www.saucedemo.com

Covers:
- TC_CART_001  Add single product → badge count becomes 1
- TC_CART_002  Add multiple products → badge reflects correct count
- TC_CART_003  Correct product name appears in cart
- TC_CART_004  Remove product from product listing page
- TC_CART_005  Remove product from within the cart page
- TC_CART_006  Continue shopping returns to products page
- TC_CART_007  Cart persists after navigating away
"""

import pytest
from pages.products_page import ProductsPage
from pages.cart_page import CartPage
from data.test_data import Products


@pytest.mark.cart
@pytest.mark.smoke
class TestCart:

    def test_add_single_product_badge(self, authenticated_driver, log_test):
        """TC_CART_001 — Adding one product increments badge to 1."""
        products = ProductsPage(authenticated_driver)
        products.add_product_to_cart(Products.SAUCE_LABS_BACKPACK)
        assert products.get_cart_badge_count() == 1

    def test_add_multiple_products_badge(self, authenticated_driver, log_test):
        """TC_CART_002 — Adding two products increments badge to 2."""
        products = ProductsPage(authenticated_driver)
        products.add_product_to_cart(Products.SAUCE_LABS_BACKPACK)
        products.add_product_to_cart(Products.SAUCE_LABS_BIKE_LIGHT)
        assert products.get_cart_badge_count() == 2

    def test_product_appears_in_cart(self, authenticated_driver, log_test):
        """TC_CART_003 — Added product name appears in the cart view."""
        target = Products.SAUCE_LABS_BACKPACK
        products = ProductsPage(authenticated_driver)
        products.add_product_to_cart(target)
        products.go_to_cart()

        cart = CartPage(authenticated_driver)
        assert cart.is_on_cart_page()
        assert cart.is_item_in_cart(target), (
            f"'{target}' not found in cart. Cart contents: {cart.get_cart_item_names()}"
        )

    def test_remove_from_products_page(self, authenticated_driver, log_test):
        """TC_CART_004 — Removing a product from the product page zeroes badge."""
        products = ProductsPage(authenticated_driver)
        products.add_product_to_cart(Products.SAUCE_LABS_BACKPACK)
        assert products.get_cart_badge_count() == 1

        products.remove_product_from_cart(Products.SAUCE_LABS_BACKPACK)
        assert products.get_cart_badge_count() == 0

    def test_remove_from_cart_page(self, authenticated_driver, log_test):
        """TC_CART_005 — Removing a product from the cart page empties the cart."""
        target = Products.SAUCE_LABS_BIKE_LIGHT
        products = ProductsPage(authenticated_driver)
        products.add_product_to_cart(target)
        products.go_to_cart()

        cart = CartPage(authenticated_driver)
        assert cart.get_cart_item_count() == 1
        cart.remove_item_by_name(target)
        assert cart.get_cart_item_count() == 0

    def test_continue_shopping_returns_to_products(self, authenticated_driver, log_test):
        """TC_CART_006 — 'Continue Shopping' button returns to the products page."""
        products = ProductsPage(authenticated_driver)
        products.go_to_cart()

        cart = CartPage(authenticated_driver)
        cart.continue_shopping()

        products_again = ProductsPage(authenticated_driver)
        assert products_again.is_on_products_page(), (
            f"Not on products page after continuing. URL: {authenticated_driver.current_url}"
        )

    def test_cart_persists_after_navigation(self, authenticated_driver, log_test):
        """TC_CART_007 — Cart contents survive navigation away and back."""
        target = Products.SAUCE_LABS_FLEECE_JACKET
        products = ProductsPage(authenticated_driver)
        products.add_product_to_cart(target)

        # Navigate to cart and back
        products.go_to_cart()
        CartPage(authenticated_driver).continue_shopping()

        products_back = ProductsPage(authenticated_driver)
        assert products_back.get_cart_badge_count() == 1, "Cart badge lost after navigation"
