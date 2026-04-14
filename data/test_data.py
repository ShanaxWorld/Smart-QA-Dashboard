"""
Centralized test data — keeps test files clean and data-driven.
"""


class Users:
    VALID = {"username": "standard_user", "password": "secret_sauce"}
    LOCKED = {"username": "locked_out_user", "password": "secret_sauce"}
    PROBLEM = {"username": "problem_user", "password": "secret_sauce"}
    INVALID = {"username": "invalid_user", "password": "wrong_password"}
    EMPTY = {"username": "", "password": ""}
    EMPTY_PASSWORD = {"username": "standard_user", "password": ""}


class Products:
    SAUCE_LABS_BACKPACK = "Sauce Labs Backpack"
    SAUCE_LABS_BIKE_LIGHT = "Sauce Labs Bike Light"
    SAUCE_LABS_BOLT_T_SHIRT = "Sauce Labs Bolt T-Shirt"
    SAUCE_LABS_FLEECE_JACKET = "Sauce Labs Fleece Jacket"
    SAUCE_LABS_ONESIE = "Sauce Labs Onesie"
    TEST_ALL_THE_THINGS_T_SHIRT = "Test.allTheThings() T-Shirt (Red)"

    ALL_PRODUCTS = [
        SAUCE_LABS_BACKPACK,
        SAUCE_LABS_BIKE_LIGHT,
        SAUCE_LABS_BOLT_T_SHIRT,
        SAUCE_LABS_FLEECE_JACKET,
        SAUCE_LABS_ONESIE,
        TEST_ALL_THE_THINGS_T_SHIRT,
    ]

    SEARCH_TERMS = ["Sauce", "Bike", "Jacket", "Bolt"]


class CheckoutInfo:
    VALID = {"first": "John", "last": "Doe", "postal": "12345"}
    EMPTY_FIRST = {"first": "", "last": "Doe", "postal": "12345"}
    EMPTY_LAST = {"first": "John", "last": "", "postal": "12345"}
    EMPTY_POSTAL = {"first": "John", "last": "Doe", "postal": ""}


class ErrorMessages:
    INVALID_CREDENTIALS = "Epic sadface: Username and password do not match any user in this service"
    LOCKED_OUT = "Epic sadface: Sorry, this user has been locked out."
    USERNAME_REQUIRED = "Epic sadface: Username is required"
    PASSWORD_REQUIRED = "Epic sadface: Password is required"
    FIRST_NAME_REQUIRED = "Error: First Name is required"
    LAST_NAME_REQUIRED = "Error: Last Name is required"
    POSTAL_REQUIRED = "Error: Postal Code is required"
