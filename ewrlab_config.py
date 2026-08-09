"""
ewrlab_config.py — Central configuration for the ewrlab WooCommerce smoke suite.

Edit this file to match YOUR site. The test and conftest files read from here,
so you should never need to touch them unless you add new tests.

Part of:  https://github.com/AeolusUX/EWR-Lab-WooCommerce-Smoke-Test
Author:   EWR Lab (https://ewrlab.com)
Licence:  MIT
"""

# ─────────────────────────────────────────────────────────────────────────────
# 1. SITE
# ─────────────────────────────────────────────────────────────────────────────
EWRLAB_BASE      = "https://www.hairweavon.com"
EWRLAB_SITE_SLUG = "hairweavon"   # used in report filenames (no spaces/special chars)

# WooCommerce path prefixes (most installs use "/cart/" and "/checkout/",
# but some themes/configs use "/shop/cart/" etc.)
EWRLAB_CART_PATH     = "/shop/cart/"
EWRLAB_CHECKOUT_PATH = "/shop/checkout/"

# ─────────────────────────────────────────────────────────────────────────────
# 2. TEST CUSTOMER  (used for the checkout form-fill — never submitted
#    unless COD is enabled, so use a safe dummy identity)
# ─────────────────────────────────────────────────────────────────────────────
EWRLAB_CUSTOMER = {
    "first_name": "Ewrlab",
    "last_name":  "Tester",
    "email":      "ewrlab-test@example.com",
    "phone":      "0850000000",
    "address_1":  "1 Ewrlab Street",
    "city":       "Dublin",
    "postcode":   "D01XYZ0",
    "country":    "IE",
}

# ─────────────────────────────────────────────────────────────────────────────
# 3. PRODUCT TARGETS
#    Provide one simple and one variable product URL from your catalogue.
#    The variable product also needs its attribute → value mapping so the
#    test can select a variation before adding to cart.
# ─────────────────────────────────────────────────────────────────────────────
EWRLAB_SIMPLE_PRODUCT_URL   = "https://www.hairweavon.com/product/ultra-hold-bond-hair-system-adhesive/"
EWRLAB_VARIABLE_PRODUCT_URL = "https://www.hairweavon.com/product/tabu-wig-synthetic-lace-front-ellen-wille/"

# Inspect the variable product\'s <select> elements to get the exact
# `name` attribute and the option `value` you want to choose.
# Example: {"attribute_pa_colour": "midnight-blue"}
EWRLAB_VARIATION_ATTRS = {
    "attribute_pa_ellen-wille-colour": "rose-blonde-rooted",
}

# ─────────────────────────────────────────────────────────────────────────────
# 4. CSS / ARIA SELECTORS
#    Tune these if your theme overrides WooCommerce default markup.
# ─────────────────────────────────────────────────────────────────────────────
EWRLAB_SEL = {
    # Shop archive page
    "product_grid_item":  "ul.products li.product",

    # Single product page
    "single_add":         "button.single_add_to_cart_button",

    # Cart page
    "cart_contents":      "form.woocommerce-cart-form, .cart_item, "
                          "table.shop_table, .wc-block-cart",
    "cart_empty_text":    "basket is currently empty",

    # Checkout page
    "checkout_form":      "form.checkout, form.wc-block-checkout",
    "place_order_btn":    "#place_order",
    "cod_radio":          "#payment_method_cod",
    "payment_step":       "#payment, .wc-block-checkout__payment-method",
    "order_received":     ".woocommerce-order, .woocommerce-thankyou-order-received",
}

# ─────────────────────────────────────────────────────────────────────────────
# 5. COOKIE CONSENT
#    Button labels the dismiss helper will look for (tried in order).
# ─────────────────────────────────────────────────────────────────────────────
EWRLAB_COOKIE_BUTTONS = ["Reject All", "Accept All"]

# ─────────────────────────────────────────────────────────────────────────────
# 6. TIMEOUTS (milliseconds)
# ─────────────────────────────────────────────────────────────────────────────
EWRLAB_TIMEOUT        = 15000   # general element wait
EWRLAB_AJAX_TIMEOUT   = 15000   # add-to-cart XHR wait
EWRLAB_ORDER_TIMEOUT  = 30000   # place-order redirect wait
EWRLAB_COOKIE_TIMEOUT = 2000    # cookie banner dismiss attempt

# ─────────────────────────────────────────────────────────────────────────────
# 7. BROWSER OPTIONS  (used by conftest.py)
# ─────────────────────────────────────────────────────────────────────────────
EWRLAB_HEADLESS = True    # set False to watch the browser during debugging
EWRLAB_SLOW_MO  = 0       # ms delay between Playwright actions (0 = full speed)
