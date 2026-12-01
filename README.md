# Demo Shop QA: automated UI tests and accessibility audit

A sample of the **Automated Test Starter** and **Website QA and Accessibility Audit** services, built against
[Sauce Demo](https://www.saucedemo.com), a public shop made for test-automation practice.

| What | Detail |
| --- | --- |
| Stack | Python 3.12, Playwright, pytest, axe-core, GitHub Actions |
| Coverage | 19 checks: login, cart, sorting, checkout, form validation, 5-page accessibility scan |
| Run time | About 80 seconds on a laptop |
| Reports | `reports/test-report.html` (results, with screenshots and traces on failure) and `reports/accessibility-report.html` |

## What is tested

| Journey | Checks |
| --- | --- |
| Login | Valid login, wrong password, locked-out user, empty username, logout blocks protected pages |
| Cart | Add two items (badge and cart contents), remove item, sort by price both ways, sort by name |
| Checkout | Full purchase with correct item total, each required field validated |
| Accessibility | Login, product list, product detail, cart and checkout form scanned against WCAG 2.2 A/AA and best practice |

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
python -m pytest                  # everything
python -m pytest -m smoke         # the 4 most important journeys only
python -m pytest -m a11y          # accessibility audit only
python -m pytest --headed         # watch the browser
```

### Accessibility as a quality gate

By default the accessibility tests run in **audit mode**: they record findings in the report and pass. To fail the
build on serious problems, set `A11Y_FAIL_ON`:

```bash
A11Y_FAIL_ON=critical,serious python -m pytest -m a11y
```

## Design choices

- **Page Object Model** (`pages/shop.py`): tests read like user journeys; a UI change is fixed in one place.
- **Stable locators**: the site's `data-test` attributes and accessible roles, never brittle CSS paths.
- **Debuggable failures**: screenshot and Playwright trace kept for every failed test.
- **CI ready**: GitHub Actions runs on every push and nightly, and uploads both reports.
- **No secrets in code**: test accounts come from environment variables (`SHOP_USER`, `SHOP_PASSWORD`), with the
  site's public demo accounts as defaults.

Automated scanners find roughly a third of accessibility issues. A full audit adds manual keyboard,
screen-reader, zoom and colour-contrast checks.
