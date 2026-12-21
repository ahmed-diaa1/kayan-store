"""Capture the screenshots used in the README.

Starts from a seeded database, drives the real interface with a headless
browser, and writes PNGs to docs/screenshots/. Nothing is mocked: every page is
what the running app served.

    BASE_URL=http://127.0.0.1:8000 \
    ADMIN_EMAIL=... ADMIN_PASSWORD=... python scripts/screenshots.py
"""

import os
import re
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"

DESKTOP = {"width": 1440, "height": 950}
MOBILE = {"width": 414, "height": 896}


def wait_for_server(timeout=30):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"{BASE}/api/v1/health", timeout=1)
            return
        except Exception:
            time.sleep(0.3)
    raise SystemExit(f"no server at {BASE}")


def shot(page, name, full=False):
    OUT.mkdir(parents=True, exist_ok=True)
    page.wait_for_timeout(350)
    if full:
        # A sticky header is painted at the top of a full-page capture and again
        # where the viewport was, so pin it for the length of the shot. The app
        # sends style-src 'self', so an injected <style> is refused; touching the
        # CSSOM directly is allowed and does the same job.
        page.evaluate("document.querySelector('.site-header').style.position = 'static'")
        page.screenshot(path=str(OUT / name), full_page=True)
        page.evaluate("document.querySelector('.site-header').style.position = ''")
    else:
        page.screenshot(path=str(OUT / name), full_page=False)
    print("captured", name)


def main():
    wait_for_server()
    stamp = str(int(time.time()))
    customer_email = f"layla.{stamp}@example.com"
    customer_password = "correct-horse-battery"

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport=DESKTOP, device_scale_factor=2)
        page = ctx.new_page()

        # Catalogue
        page.goto(f"{BASE}/")
        shot(page, "01-home.png")
        page.goto(f"{BASE}/products")
        shot(page, "02-catalogue.png", full=True)
        page.goto(f"{BASE}/products?category=audio&sort=price-asc")
        shot(page, "03-catalogue-filtered.png")
        page.goto(f"{BASE}/product/halo-over-ear-headphones")
        shot(page, "04-product.png")

        # Register, then buy through the interface
        page.goto(f"{BASE}/register")
        page.fill("input[name=name]", "Layla Hassan")
        page.fill("input[name=email]", customer_email)
        page.fill("input[name=password]", customer_password)
        page.fill("input[name=confirm]", customer_password)
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")

        page.goto(f"{BASE}/product/halo-over-ear-headphones")
        page.click(".buy button[type=submit]")
        page.wait_for_load_state("networkidle")
        page.goto(f"{BASE}/product/lumen-desk-lamp")
        page.click(".buy button[type=submit]")
        page.wait_for_load_state("networkidle")
        shot(page, "05-cart.png")

        page.goto(f"{BASE}/checkout")
        page.fill("input[name=name]", "Layla Hassan")
        page.fill("input[name=line1]", "14 Sharia 26 July")
        page.fill("input[name=city]", "Cairo")
        page.fill("input[name=postal]", "11511")
        page.fill("input[name=country]", "Egypt")
        page.click("[data-fill-test-card]")
        shot(page, "06-checkout.png", full=True)
        page.click(".summary button[type=submit]")
        page.wait_for_load_state("networkidle")
        order_url = page.url
        shot(page, "07-order-confirmation.png")

        page.goto(f"{BASE}/account/orders")
        shot(page, "08-account-orders.png")

        # Mobile viewport
        mobile = browser.new_context(viewport=MOBILE, device_scale_factor=2)
        mpage = mobile.new_page()
        mpage.goto(f"{BASE}/")
        shot(mpage, "09-mobile-home.png")
        mpage.goto(f"{BASE}/products")
        shot(mpage, "10-mobile-catalogue.png")

        # Admin
        if ADMIN_EMAIL and ADMIN_PASSWORD:
            actx = browser.new_context(viewport=DESKTOP, device_scale_factor=2)
            apage = actx.new_page()
            apage.goto(f"{BASE}/login")
            apage.fill("input[name=email]", ADMIN_EMAIL)
            apage.fill("input[name=password]", ADMIN_PASSWORD)
            apage.click("button[type=submit]")
            apage.wait_for_load_state("networkidle")
            apage.goto(f"{BASE}/admin/")
            shot(apage, "11-admin-overview.png", full=True)
            apage.goto(f"{BASE}/admin/products")
            shot(apage, "12-admin-products.png")
            apage.goto(order_url.replace("/orders/", "/admin/orders/"))
            shot(apage, "13-admin-order.png")
            apage.goto(f"{BASE}/admin/audit")
            shot(apage, "14-admin-audit.png")
        else:
            print("ADMIN_EMAIL / ADMIN_PASSWORD not set, skipped admin screenshots")

        browser.close()

    print("done")


if __name__ == "__main__":
    main()
