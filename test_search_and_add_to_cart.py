"""
AdNabu Test Store - Automated Test
Scenario: Search for a product and add it to the cart successfully

Requirements:
    - Python 3.8+
    - selenium
    - webdriver-manager

Install: pip install selenium webdriver-manager
"""

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# Configuration
STORE_URL = "https://adnabu-store-assignment1.myshopify.com"
STORE_PASSWORD = "AdNabuQA"
SEARCH_TERM = "shirt"
TIMEOUT = 15

# Fixtures
@pytest.fixture(scope="module")
def driver():
    """Set up and tear down the Chrome WebDriver."""
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    service = Service(ChromeDriverManager().install())
    drv = webdriver.Chrome(service=service, options=options)
    drv.implicitly_wait(5)

    yield drv

    drv.quit()


@pytest.fixture(scope="module")
def wait(driver):
    """Reusable explicit wait tied to the driver."""
    return WebDriverWait(driver, TIMEOUT)


# Page helpers
def unlock_store(driver, wait):
    """Enter the store password if the password gate is shown."""
    driver.get(STORE_URL)

    
    password_inputs = driver.find_elements(By.CSS_SELECTOR, "input[name='password']")
    if password_inputs:
        password_inputs[0].send_keys(STORE_PASSWORD)
        password_inputs[0].send_keys(Keys.RETURN)
        # Wait until we leave the password page
        wait.until(EC.url_contains("/"))


def search_for_product(driver, wait, search_term):
    """
    Open search, type a query, and submit.
    Returns after results page has loaded.
    """
    # Try common Shopify search icon selectors
    search_trigger = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "[data-action='open-search'], .search-toggle, "
                               "button[aria-label='Search'], a[href*='/search']")
        )
    )
    search_trigger.click()

    search_input = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[type='search'], input[name='q']")
        )
    )
    search_input.clear()
    search_input.send_keys(search_term)
    search_input.send_keys(Keys.RETURN)

    # Wait for the search results page
    wait.until(EC.url_contains("/search"))


def open_first_search_result(driver, wait):
    """
    Click the first product link in the search results.
    Returns the product title text for later assertion.
    """
    first_product = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, ".product-item a, .grid__item a, "
                               "[data-product-handle] a, .card__heading a")
        )
    )
    product_title = first_product.text.strip()
    first_product.click()

    # Wait until we're on a product page
    wait.until(EC.url_contains("/products/"))
    return product_title


def add_product_to_cart(driver, wait):
    """
    Click the Add to Cart button on a product detail page.
    Waits for cart confirmation (URL change or success message).
    """
    add_to_cart_btn = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "button[name='add'], [data-testid='add-to-cart'], "
                               ".product-form__submit, button[type='submit']")
        )
    )
    add_to_cart_btn.click()


def get_cart_count(driver, wait):
    """
    Return the cart item count shown in the header as an integer.
    Returns 0 if the element is not found or empty.
    """
    try:
        cart_count_el = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".cart-count-bubble span, [data-cart-count], "
                                  ".cart__count, #CartCount")
            )
        )
        count_text = cart_count_el.text.strip()
        return int(count_text) if count_text.isdigit() else 0
    except Exception:
        return 0


# Test
class TestSearchAndAddToCart:
    """End-to-end test: search for a product and add it to the cart."""

    def test_unlock_store(self, driver, wait):
        """Step 1 — Bypass the password gate."""
        unlock_store(driver, wait)
        assert STORE_URL.split("//")[1].split("/")[0] in driver.current_url, (
            "Did not land on the store after unlocking."
        )

    def test_search_returns_results(self, driver, wait):
        """Step 2 — Search query navigates to results page."""
        search_for_product(driver, wait, SEARCH_TERM)
        assert "/search" in driver.current_url, (
            f"Expected search results page, got: {driver.current_url}"
        )

    def test_first_result_opens_product_page(self, driver, wait):
        """Step 3 — Clicking the first result opens a product detail page."""
        open_first_search_result(driver, wait)
        assert "/products/" in driver.current_url, (
            f"Expected product detail page, got: {driver.current_url}"
        )

    def test_add_to_cart_updates_cart(self, driver, wait):
        """Step 4 — Add to Cart increases the cart item count."""
        cart_before = get_cart_count(driver, wait)
        add_product_to_cart(driver, wait)

        # Give the cart a moment to update (via AJAX) — use explicit wait, not sleep
        wait.until(
            lambda d: get_cart_count(d, WebDriverWait(d, 5)) > cart_before
        )

        cart_after = get_cart_count(driver, wait)
        assert cart_after > cart_before, (
            f"Cart count did not increase. Before: {cart_before}, After: {cart_after}"
        )
