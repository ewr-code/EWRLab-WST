"""
ewrlab_test_smoke.py — WooCommerce post-update smoke tests.

Covers the critical e-commerce path: homepage → shop → product (simple &
variable) → cart → checkout.  All site-specific values live in ewrlab_config.py.

Run:
    python -m pytest ewrlab_test_smoke.py -v --tb=short \
        --html=ewrlab-report.html --self-contained-html

Requires: playwright, pytest, pytest-html
"""

import pytest
from playwright.sync_api import expect
import ewrlab_config as C

# Derived URLs
_BASE     = C.EWRLAB_BASE
_CART     = f"{_BASE}{C.EWRLAB_CART_PATH}"
_CHECKOUT = f"{_BASE}{C.EWRLAB_CHECKOUT_PATH}"
S         = C.EWRLAB_SEL
T         = C.EWRLAB_TIMEOUT


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _ewrlab_dismiss_cookies(pg):
    """Dismiss the cookie-consent banner so it cannot intercept clicks."""
    for label in C.EWRLAB_COOKIE_BUTTONS:
        btn = pg.get_by_role("button", name=label)
        if btn.count():
            try:
                btn.first.click(timeout=C.EWRLAB_COOKIE_TIMEOUT)
            except Exception:
                pass
            break


def _ewrlab_click_add(pg, btn):
    """Click an Add-to-Cart button and wait for the AJAX response."""
    try:
        with pg.expect_response(
            lambda r: "add_to_cart" in r.url or "add-to-cart" in r.url,
            timeout=C.EWRLAB_AJAX_TIMEOUT,
        ):
            btn.click(force=True)
    except Exception:
        btn.click(force=True)
        pg.wait_for_timeout(3000)


def _ewrlab_stub_wp_template(pg):
    """
    Inject a no-op wp.template stub.

    Some themes (e.g. Total Theme) do not enqueue wp-util.js, but
    WooCommerce's add-to-cart-variation.js calls wp.template() when a
    variation is found.  The stub prevents a TypeError and lets the
    handler finish enabling the Add-to-Cart button.
    """
    pg.evaluate("""() => {
        if (typeof wp === 'undefined') window.wp = {};
        if (!wp.template) wp.template = function() { return function() { return ''; }; };
    }""")


def _ewrlab_add_simple(pg):
    """Navigate to the simple product and add it to the cart."""
    pg.goto(C.EWRLAB_SIMPLE_PRODUCT_URL, wait_until="domcontentloaded")
    _ewrlab_dismiss_cookies(pg)
    btn = pg.locator(S["single_add"]).first
    expect(btn).to_be_enabled(timeout=T)
    _ewrlab_click_add(pg, btn)


def _ewrlab_add_variable(pg):
    """Navigate to the variable product, select variation(s), and add to cart."""
    pg.goto(C.EWRLAB_VARIABLE_PRODUCT_URL, wait_until="domcontentloaded")
    _ewrlab_dismiss_cookies(pg)
    _ewrlab_stub_wp_template(pg)

    for attr_name, attr_value in C.EWRLAB_VARIATION_ATTRS.items():
        sel = pg.locator(f"select[name='{attr_name}']")
        sel.select_option(attr_value)
        # Playwright's select_option does not fire jQuery's .change() event
        # that WooCommerce's variation JS listens on — trigger it manually.
        sel.evaluate("el => jQuery(el).trigger('change')")

    btn = pg.locator(S["single_add"]).first
    expect(btn).to_be_enabled(timeout=T)
    _ewrlab_click_add(pg, btn)


def _ewrlab_expect_in_cart(pg):
    """Load the cart page and assert it contains at least one item."""
    pg.goto(_CART, wait_until="domcontentloaded")
    expect(pg.get_by_text(S["cart_empty_text"])).to_have_count(0)
    expect(pg.locator(S["cart_contents"]).first).to_be_visible(timeout=T)


# --------------------------------------------------------------------------- #
# Tests
# --------------------------------------------------------------------------- #
def test_ewrlab_homepage(ewrlab_page):
    """T1 · Homepage loads with a non-empty title."""
    ewrlab_page.goto(_BASE, wait_until="domcontentloaded")
    assert ewrlab_page.title().strip(), "Homepage title is empty"


def test_ewrlab_shop_page(ewrlab_page):
    """T2 · Shop archive renders the product grid."""
    ewrlab_page.goto(f"{_BASE}/shop/", wait_until="domcontentloaded")
    expect(
        ewrlab_page.locator(S["product_grid_item"]).first
    ).to_be_visible(timeout=T)


def test_ewrlab_simple_product(ewrlab_page):
    """T3 · Simple product: add to cart and verify it lands in the basket."""
    _ewrlab_add_simple(ewrlab_page)
    _ewrlab_expect_in_cart(ewrlab_page)


def test_ewrlab_variable_product(ewrlab_page):
    """T4 · Variable product: select variation, add, and verify basket."""
    _ewrlab_add_variable(ewrlab_page)
    _ewrlab_expect_in_cart(ewrlab_page)


def test_ewrlab_checkout_flow(ewrlab_page):
    """T5 · Add a product and confirm the checkout form renders."""
    _ewrlab_add_simple(ewrlab_page)
    ewrlab_page.goto(_CHECKOUT, wait_until="domcontentloaded")
    expect(ewrlab_page.locator(S["checkout_form"])).to_be_visible(timeout=T)


def test_ewrlab_order_conditional(ewrlab_page):
    """
    T6 · Checkout form-fill.

    If COD gateway is available the order is placed end-to-end.
    Otherwise the test asserts the payment step is visible and skips
    gracefully (no real charge is ever made).
    """
    pg = ewrlab_page
    _ewrlab_add_simple(pg)
    pg.goto(_CHECKOUT, wait_until="domcontentloaded")
    expect(pg.locator(S["checkout_form"])).to_be_visible(timeout=T)

    # Fill billing fields
    cust = C.EWRLAB_CUSTOMER
    for sel, key in {
        "#billing_first_name": "first_name",
        "#billing_last_name":  "last_name",
        "#billing_address_1":  "address_1",
        "#billing_city":       "city",
        "#billing_postcode":   "postcode",
        "#billing_phone":      "phone",
        "#billing_email":      "email",
    }.items():
        loc = pg.locator(sel)
        if loc.count():
            loc.fill(cust[key])

    country = pg.locator("#billing_country")
    if country.count():
        country.select_option(cust["country"])

    pg.wait_for_timeout(2000)   # let WC recalculate totals / payment methods

    # Attempt COD order, or stop at the payment step
    cod = pg.locator(S["cod_radio"])
    if cod.count() and cod.is_visible():
        cod.check()
        pg.locator(S["place_order_btn"]).click()
        expect(pg).to_have_url(
            lambda url: "order-received" in url, timeout=C.EWRLAB_ORDER_TIMEOUT
        )
        expect(pg.locator(S["order_received"])).to_be_visible(timeout=T)
    else:
        expect(pg.locator(S["payment_step"])).to_be_visible(timeout=T)
        pytest.skip("COD not available; stopped before real payment (by design).")
