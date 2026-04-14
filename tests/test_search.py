"""
Test suite: Product search and sorting
Target: https://www.saucedemo.com/inventory.html

Covers:
- TC_SEARCH_001  All expected products are listed
- TC_SEARCH_002  Sort A→Z produces alphabetically ordered names
- TC_SEARCH_003  Sort Z→A is the reverse of A→Z
- TC_SEARCH_004  Sort price low→high produces ascending prices
- TC_SEARCH_005  Sort price high→low produces descending prices
- TC_SEARCH_006  Product name contains expected search keyword
"""

import pytest
from pages.products_page import ProductsPage
from data.test_data import Products


@pytest.mark.search
@pytest.mark.smoke
class TestSearch:

    def test_all_products_displayed(self, authenticated_driver, log_test):
        """TC_SEARCH_001 — inventory page shows all 6 products."""
        products = ProductsPage(authenticated_driver)
        count = products.get_product_count()
        assert count == 6, f"Expected 6 products, found {count}"

    def test_sort_az(self, authenticated_driver, log_test):
        """TC_SEARCH_002 — A→Z sort produces alphabetically ordered names."""
        products = ProductsPage(authenticated_driver)
        products.sort_by("az")
        names = products.get_all_product_names()
        assert names == sorted(names), f"Products not sorted A→Z: {names}"

    def test_sort_za(self, authenticated_driver, log_test):
        """TC_SEARCH_003 — Z→A sort is reverse alphabetical."""
        products = ProductsPage(authenticated_driver)
        products.sort_by("za")
        names = products.get_all_product_names()
        assert names == sorted(names, reverse=True), f"Products not sorted Z→A: {names}"

    def test_sort_price_low_high(self, authenticated_driver, log_test):
        """TC_SEARCH_004 — Low→High sort shows ascending prices."""
        products = ProductsPage(authenticated_driver)
        products.sort_by("lohi")
        prices = products.get_all_product_prices()
        assert prices == sorted(prices), f"Prices not ascending: {prices}"

    def test_sort_price_high_low(self, authenticated_driver, log_test):
        """TC_SEARCH_005 — High→Low sort shows descending prices."""
        products = ProductsPage(authenticated_driver)
        products.sort_by("hilo")
        prices = products.get_all_product_prices()
        assert prices == sorted(prices, reverse=True), f"Prices not descending: {prices}"

    @pytest.mark.parametrize("keyword", Products.SEARCH_TERMS)
    def test_product_keyword_present(self, authenticated_driver, log_test, keyword):
        """TC_SEARCH_006 — At least one product name contains each keyword."""
        products = ProductsPage(authenticated_driver)
        found = products.search_product(keyword)
        assert found, f"No product found containing keyword '{keyword}'"
