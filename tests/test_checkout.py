"""
Test suite: End-to-end checkout flow
Target: https://www.saucedemo.com

Covers:
- TC_CHECKOUT_001  Complete checkout flow with valid data
- TC_CHECKOUT_002  Order summary shows correct item
- TC_CHECKOUT_003  Checkout step-one: empty first name triggers error
- TC_CHECKOUT_004  Checkout step-one: empty last name triggers error
- TC_CHECKOUT_005  Checkout step-one: empty postal code triggers error
- TC_CHECKOUT_006  Cancel on step one returns to cart
- TC_CHECKOUT_007  Total price on summary matches item price + tax
"""

import pytest
from pages.products_page import ProductsPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from data.test_data import Products, CheckoutInfo, ErrorMessages


@pytest.mark.checkout
@pytest.mark.regression
class TestCheckout:

    # ── Happy path ────────────────────────────────────────────────────────────

    def test_complete_checkout_flow(self, authenticated_driver, log_test):
        """TC_CHECKOUT_001 — Full end-to-end purchase completes successfully."""
        driver = authenticated_driver
        info = CheckoutInfo.VALID

        # Add to cart
        products = ProductsPage(driver)
        products.add_product_to_cart(Products.SAUCE_LABS_BACKPACK)
        products.go_to_cart()

        # Proceed to checkout
        cart = CartPage(driver)
        cart.proceed_to_checkout()

        # Fill info
        checkout = CheckoutPage(driver)
        assert checkout.is_on_step_one(), "Not on checkout step one"
        checkout.fill_customer_info(info["first"], info["last"], info["postal"])
        checkout.click_continue()

        # Review summary
        assert checkout.is_on_step_two(), "Not on checkout step two"
        checkout.click_finish()

        # Confirm order
        assert checkout.is_order_complete(), (
            f"Order not complete. URL: {driver.current_url}"
        )
        header = checkout.get_confirmation_header()
        assert "Thank you" in header, f"Unexpected confirmation header: {header}"

    def test_order_summary_shows_correct_item(self, authenticated_driver, log_test):
        """TC_CHECKOUT_002 — Step-two summary contains the correct product."""
        driver = authenticated_driver
        target = Products.SAUCE_LABS_BOLT_T_SHIRT

        ProductsPage(driver).add_product_to_cart(target)
        ProductsPage(driver).go_to_cart()
        CartPage(driver).proceed_to_checkout()

        checkout = CheckoutPage(driver)
        checkout.fill_customer_info(**CheckoutInfo.VALID)
        checkout.click_continue()

        assert checkout.is_on_step_two()
        summary_items = checkout.get_summary_item_names()
        assert target in summary_items, (
            f"'{target}' not in summary. Got: {summary_items}"
        )

    # ── Validation errors ─────────────────────────────────────────────────────

    def test_checkout_empty_first_name(self, authenticated_driver, log_test):
        """TC_CHECKOUT_003 — Missing first name shows validation error."""
        driver = authenticated_driver
        ProductsPage(driver).add_product_to_cart(Products.SAUCE_LABS_ONESIE)
        ProductsPage(driver).go_to_cart()
        CartPage(driver).proceed_to_checkout()

        checkout = CheckoutPage(driver)
        checkout.fill_customer_info(
            CheckoutInfo.EMPTY_FIRST["first"],
            CheckoutInfo.EMPTY_FIRST["last"],
            CheckoutInfo.EMPTY_FIRST["postal"],
        )
        checkout.click_continue()

        assert checkout.is_error_displayed()
        assert ErrorMessages.FIRST_NAME_REQUIRED in checkout.get_error_message()

    def test_checkout_empty_last_name(self, authenticated_driver, log_test):
        """TC_CHECKOUT_004 — Missing last name shows validation error."""
        driver = authenticated_driver
        ProductsPage(driver).add_product_to_cart(Products.SAUCE_LABS_ONESIE)
        ProductsPage(driver).go_to_cart()
        CartPage(driver).proceed_to_checkout()

        checkout = CheckoutPage(driver)
        checkout.fill_customer_info(
            CheckoutInfo.EMPTY_LAST["first"],
            CheckoutInfo.EMPTY_LAST["last"],
            CheckoutInfo.EMPTY_LAST["postal"],
        )
        checkout.click_continue()

        assert checkout.is_error_displayed()
        assert ErrorMessages.LAST_NAME_REQUIRED in checkout.get_error_message()

    def test_checkout_empty_postal_code(self, authenticated_driver, log_test):
        """TC_CHECKOUT_005 — Missing postal code shows validation error."""
        driver = authenticated_driver
        ProductsPage(driver).add_product_to_cart(Products.SAUCE_LABS_ONESIE)
        ProductsPage(driver).go_to_cart()
        CartPage(driver).proceed_to_checkout()

        checkout = CheckoutPage(driver)
        checkout.fill_customer_info(
            CheckoutInfo.EMPTY_POSTAL["first"],
            CheckoutInfo.EMPTY_POSTAL["last"],
            CheckoutInfo.EMPTY_POSTAL["postal"],
        )
        checkout.click_continue()

        assert checkout.is_error_displayed()
        assert ErrorMessages.POSTAL_REQUIRED in checkout.get_error_message()

    def test_cancel_checkout_returns_to_cart(self, authenticated_driver, log_test):
        """TC_CHECKOUT_006 — Cancelling step one returns user to cart."""
        driver = authenticated_driver
        ProductsPage(driver).add_product_to_cart(Products.SAUCE_LABS_BACKPACK)
        ProductsPage(driver).go_to_cart()
        CartPage(driver).proceed_to_checkout()

        checkout = CheckoutPage(driver)
        checkout.click_cancel()

        cart = CartPage(driver)
        assert cart.is_on_cart_page(), (
            f"Expected cart page after cancel. URL: {driver.current_url}"
        )

    def test_total_equals_subtotal_plus_tax(self, authenticated_driver, log_test):
        """TC_CHECKOUT_007 — Displayed total = subtotal + tax (within 0.01 rounding)."""
        driver = authenticated_driver
        ProductsPage(driver).add_product_to_cart(Products.SAUCE_LABS_BACKPACK)
        ProductsPage(driver).go_to_cart()
        CartPage(driver).proceed_to_checkout()

        checkout = CheckoutPage(driver)
        checkout.fill_customer_info(**CheckoutInfo.VALID)
        checkout.click_continue()

        subtotal = checkout.get_subtotal()
        total = checkout.get_total()
        tax_label = checkout.get_text(checkout.TAX_LABEL)
        tax = float(tax_label.split("$")[-1])

        expected = round(subtotal + tax, 2)
        assert abs(total - expected) <= 0.01, (
            f"Total mismatch: subtotal={subtotal} + tax={tax} = {expected}, displayed={total}"
        )
