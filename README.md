<div align="center">

<img src="assets/ewrlab-logo.png" alt="EWR Lab" width="120" />

# EWR Lab — WooCommerce Smoke Test

**Automated post-update smoke testing for WooCommerce stores.**

Server health checks via WP-CLI · Browser tests via Playwright · Branded HTML reports

[![License: MIT](https://img.shields.io/badge/License-MIT-c9a84c.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-latest-45ba63.svg)](https://playwright.dev/python/)

</div>

---

## What It Does

A two-phase smoke test designed to run **after every WordPress/WooCommerce update**:

| Phase | Where | What |
|-------|-------|------|
| **1 — Server Health** | Remote (SSH + WP-CLI) | Core checksums, DB integrity, active plugins, WP/WooCommerce/PHP versions, pending updates |
| **2 — Browser Tests** | Local (Playwright) | Homepage, shop page, simple product → cart, variable product → cart, checkout form, order placement |

Both phases are combined into a single **self-contained, branded HTML report** named `{site}-{datetime}.html`. Server health results include version badges, a health check summary table, and a collapsible active plugins list.

---

## Test Coverage

| # | Test | What It Validates |
|---|------|-------------------|
| T1 | `test_ewrlab_homepage` | Homepage loads with a non-empty title |
| T2 | `test_ewrlab_shop_page` | Shop archive renders the product grid |
| T3 | `test_ewrlab_simple_product` | Simple product: add to cart → verify basket |
| T4 | `test_ewrlab_variable_product` | Variable product: select variation → add → verify basket |
| T5 | `test_ewrlab_checkout_flow` | Add product → checkout form renders |
| T6 | `test_ewrlab_order_conditional` | Fill checkout → place order (COD) or assert payment step |

**Server Health Checks (Phase 1):**

| Check | What It Validates |
|-------|-------------------|
| Core Checksums | WordPress core files haven't been modified or compromised |
| Database Check | All DB tables pass integrity checks |
| Plugin Updates | Lists any plugins with pending updates |
| Active Plugins | Full inventory of active plugins with versions |
| Versions | WordPress, WooCommerce, and PHP version numbers |

---

## Quick Start

### Prerequisites

- **Python 3.10+**
- **SSH access** to your WordPress server (for WP-CLI checks)
- **Cloudflare**: If your site is behind Cloudflare, whitelist your local IP in **WAF → Custom Rules** with a "Skip" action so Playwright isn't blocked.

### 1. Clone & Set Up

```bash
git clone https://github.com/AeolusUX/EWR-Lab-WooCommerce-Smoke-Test.git
cd EWR-Lab-WooCommerce-Smoke-Test

python3 -m venv .venv
source .venv/bin/activate          # Linux/macOS
# .venv\Scripts\activate           # Windows

pip install playwright pytest pytest-html paramiko
playwright install chromium
```

> **Note:** `paramiko` is only required on Windows for SSH checks. Linux/macOS use native SSH.

### 2. Configure

```bash
cp .env.example .env
```

Edit `.env` with your SSH details:

```env
EWRLAB_SSH_HOST="user@your-server.com"
EWRLAB_SSH_PORT="18765"
EWRLAB_SSH_KEY="./ewrlab_id_rsa"
EWRLAB_REMOTE_WP_PATH="~/public_html"
```

Edit `ewrlab_config.py` to match your store:

- `EWRLAB_BASE` — your site URL
- `EWRLAB_SITE_SLUG` — short name for report filenames
- `EWRLAB_SIMPLE_PRODUCT_URL` — a simple (non-variable) product URL
- `EWRLAB_VARIABLE_PRODUCT_URL` — a variable product URL
- `EWRLAB_VARIATION_ATTRS` — attribute name → value mapping for the variable product
- `EWRLAB_CART_PATH` / `EWRLAB_CHECKOUT_PATH` — adjust if your theme uses non-default paths

### 3. Run

**Linux / macOS:**

```bash
chmod +x ewrlab-run.sh
./ewrlab-run.sh
```

**Windows:**

```cmd
ewrlab-run.bat
```

**Playwright tests only (no SSH checks):**

```bash
.venv/bin/pytest ewrlab_test_smoke.py -v --tb=short \
    --html=report.html --self-contained-html
```

> When running Playwright tests only, the report will show a note that SSH results are not available. Run the full suite via the shell/batch scripts to include server health data.

---

## Project Structure

```
ewrlab-smoke/
├── .env.example           # Template — SSH credentials (copy to .env)
├── .env                   # Your credentials (git-ignored)
├── .gitignore             # Keeps secrets & artifacts out of git
├── ewrlab_config.py       # All site-specific configuration
├── ewrlab_test_smoke.py   # Playwright test suite (6 tests)
├── conftest.py            # Pytest fixtures + branded report + SSH results injection
├── ewrlab_ssh_checks.py   # Cross-platform SSH health check helper (used by .bat)
├── ewrlab-run.sh          # Entry point — Linux/macOS
├── ewrlab-run.bat         # Entry point — Windows
├── ewrlab_id_rsa          # Your SSH key (git-ignored)
├── assets/
│   └── ewrlab-logo.png    # Logo used in HTML reports
├── LICENSE
└── README.md
```

### Generated at Runtime (git-ignored)

| File | Purpose |
|------|---------|
| `ewrlab_ssh_results.json` | SSH/WP-CLI check results — read by `conftest.py` and injected into the HTML report |
| `{site}-{datetime}.html` | Branded HTML report combining server health + browser test results |

---

## Configuration Reference

### `.env` — Infrastructure Secrets

| Variable | Description | Example |
|----------|-------------|---------|
| `EWRLAB_SSH_HOST` | SSH connection (`user@hostname`) | `admin@sv123.siteground.com` |
| `EWRLAB_SSH_PORT` | SSH port | `18765` |
| `EWRLAB_SSH_KEY` | Path to private SSH key | `./ewrlab_id_rsa` |
| `EWRLAB_REMOTE_WP_PATH` | WordPress root on server | `~/public_html` |

### `ewrlab_config.py` — Test Configuration

| Section | Key Variables | Purpose |
|---------|---------------|---------|
| Site | `EWRLAB_BASE`, `EWRLAB_SITE_SLUG` | Target URL and report naming |
| Paths | `EWRLAB_CART_PATH`, `EWRLAB_CHECKOUT_PATH` | WooCommerce page paths |
| Customer | `EWRLAB_CUSTOMER` | Dummy billing details for checkout test |
| Products | `EWRLAB_SIMPLE_PRODUCT_URL`, `EWRLAB_VARIABLE_PRODUCT_URL` | Test product URLs |
| Variation | `EWRLAB_VARIATION_ATTRS` | Attribute → value map for variable product |
| Selectors | `EWRLAB_SEL` | CSS selectors (tune for custom themes) |
| Cookies | `EWRLAB_COOKIE_BUTTONS` | Cookie consent button labels to auto-dismiss |
| Timeouts | `EWRLAB_TIMEOUT`, `EWRLAB_AJAX_TIMEOUT`, etc. | Wait durations in ms |
| Browser | `EWRLAB_HEADLESS`, `EWRLAB_SLOW_MO` | Playwright launch options |

---

## How the Report Works

The HTML report is generated by `pytest-html` and enhanced by `conftest.py`:

1. **Server Health Section** — injected at the top of the report, showing:
   - Version badges (WordPress, WooCommerce, PHP)
   - Health check results table (Core, DB, Plugin Updates) with ✅/⚠️ status
   - Collapsible active plugins list with name and version
   - Timestamp of when SSH checks were performed

2. **Browser Test Results** — standard pytest-html table with pass/fail/skip status

3. **Branding** — light-mode design with white background, gold accents (`#b49146`), and the EWR Lab logo

If SSH checks were skipped (e.g. running pytest directly), a notice appears in place of the server health section.

---

## Adapting to Your Theme

### Cookie Consent Banner

The suite auto-dismisses cookie banners by looking for buttons labelled in `EWRLAB_COOKIE_BUTTONS`. Update the list if your consent plugin uses different labels.

### Variable Product Selection

WooCommerce's variation JS requires a jQuery `.change()` trigger that Playwright's `select_option()` doesn't fire. The suite handles this automatically. If your variable product has **multiple dropdowns**, add each `attribute_pa_*` name/value pair to `EWRLAB_VARIATION_ATTRS`.

### `wp.template` Stub

Some themes (e.g. Total Theme) don't enqueue `wp-util.js`, but WooCommerce's variation handler calls `wp.template()`. The suite injects a no-op stub to prevent a `TypeError`. This is harmless — it only suppresses the variation description render during testing.

### Cart/Checkout Paths

If your theme or a plugin changes the default WooCommerce cart/checkout URLs, update `EWRLAB_CART_PATH` and `EWRLAB_CHECKOUT_PATH` in the config.

### Selectors

The default selectors target WooCommerce's standard markup. If your theme heavily customises the product page, cart, or checkout, inspect the relevant elements and update `EWRLAB_SEL`.

---

## Cloudflare Setup

If your store is behind Cloudflare, automated Playwright requests will be blocked by the WAF. To fix this:

1. Go to **Cloudflare Dashboard → Security → WAF → Custom Rules**
2. Create a new rule:
   - **Name:** `ewrlab-smoke-skip`
   - **Expression:** `(ip.src eq YOUR.LOCAL.IP)`
   - **Action:** **Skip** → check all (WAF, Rate Limiting, etc.)
3. Save and deploy

Replace `YOUR.LOCAL.IP` with your machine's public IP (check at [whatismyip.com](https://whatismyip.com)).

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: playwright` | Use `.venv/bin/pytest` (not system `pytest`). The shell scripts handle this automatically. |
| `externally-managed-environment` | You're installing outside the venv. Activate it first: `source .venv/bin/activate` |
| Cloudflare blocks tests | Whitelist your IP in Cloudflare WAF (see above) |
| Variable product button stays disabled | Check `EWRLAB_VARIATION_ATTRS` — the attribute name and value must exactly match the `<select>` on the product page |
| `TimeoutError` on Add to Cart | May be a cookie banner intercepting clicks — verify `EWRLAB_COOKIE_BUTTONS` labels match your site |
| SSH: `command not found: wp` | WP-CLI may not be in the remote `$PATH`. Try setting the full path in the SSH heredoc. |
| Cart page shows "basket is empty" | Your cart path may differ — update `EWRLAB_CART_PATH` |
| SSH results missing from report | Run via `ewrlab-run.sh` / `ewrlab-run.bat` — running `pytest` directly skips the SSH phase |
| `paramiko` import error (Windows) | Install it: `.venv\Scripts\pip install paramiko` |

---

## When to Run

- ✅ After **WordPress core** updates
- ✅ After **WooCommerce** updates
- ✅ After **theme** updates
- ✅ After **plugin** updates (especially payment gateways, shipping, caching)
- ✅ After **PHP version** changes
- ✅ After **server migrations**
- ✅ As a **scheduled cron job** for continuous monitoring

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

<div align="center">

**Built by [EWR Lab](https://ewrlab.com)** — AI-First Visibility Solutions for WooCommerce

</div>
