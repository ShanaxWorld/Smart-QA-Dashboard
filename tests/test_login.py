"""
Test suite: Login functionality
Target: https://www.saucedemo.com

Covers:
- TC_LOGIN_001  Valid login → redirected to products page
- TC_LOGIN_002  Invalid credentials → error message shown
- TC_LOGIN_003  Locked-out user → specific error message
- TC_LOGIN_004  Empty username → validation error
- TC_LOGIN_005  Empty password → validation error
- TC_LOGIN_006  Successful logout
"""

import pytest
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from data.test_data import Users, ErrorMessages


@pytest.mark.login
@pytest.mark.smoke
class TestLogin:

    def test_valid_login(self, driver, log_test):
        """TC_LOGIN_001 — valid credentials land on products page."""
        login = LoginPage(driver)
        login.open_login_page()
        login.login(Users.VALID["username"], Users.VALID["password"])

        products = ProductsPage(driver)
        assert products.is_on_products_page(), (
            f"Expected to be on products page. Current URL: {driver.current_url}"
        )
        assert products.get_page_title() == "Products"

    def test_invalid_credentials(self, driver, log_test):
        """TC_LOGIN_002 — wrong credentials show error message."""
        login = LoginPage(driver)
        login.open_login_page()
        login.login(Users.INVALID["username"], Users.INVALID["password"])

        assert login.is_error_displayed(), "Error message not shown for invalid credentials"
        error = login.get_error_message()
        assert ErrorMessages.INVALID_CREDENTIALS in error, (
            f"Unexpected error text: {error}"
        )

    def test_locked_out_user(self, driver, log_test):
        """TC_LOGIN_003 — locked user gets specific error."""
        login = LoginPage(driver)
        login.open_login_page()
        login.login(Users.LOCKED["username"], Users.LOCKED["password"])

        assert login.is_error_displayed()
        error = login.get_error_message()
        assert ErrorMessages.LOCKED_OUT in error, f"Unexpected error: {error}"

    def test_empty_username(self, driver, log_test):
        """TC_LOGIN_004 — empty username triggers required-field error."""
        login = LoginPage(driver)
        login.open_login_page()
        login.login(Users.EMPTY["username"], Users.VALID["password"])

        assert login.is_error_displayed()
        assert ErrorMessages.USERNAME_REQUIRED in login.get_error_message()

    def test_empty_password(self, driver, log_test):
        """TC_LOGIN_005 — empty password triggers required-field error."""
        login = LoginPage(driver)
        login.open_login_page()
        login.login(Users.VALID["username"], Users.EMPTY_PASSWORD["password"])

        assert login.is_error_displayed()
        assert ErrorMessages.PASSWORD_REQUIRED in login.get_error_message()

    def test_logout(self, authenticated_driver, log_test):
        """TC_LOGIN_006 — logged-in user can log out and is returned to login."""
        driver = authenticated_driver
        products = ProductsPage(driver)
        products.logout()

        login = LoginPage(driver)
        # Wait for the page to navigate away from inventory
        login.wait_for_url_not_contains("inventory")
        assert "inventory" not in driver.current_url, (
            f"Still on inventory after logout. URL: {driver.current_url}"
        )
        assert login.is_present(login.LOGIN_BUTTON, timeout=10), (
            "Login button not visible after logout"
        )
