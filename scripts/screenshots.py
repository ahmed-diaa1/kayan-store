"""Capture the screenshots used in the README.

Drives the running application with a headless browser at the two sizes the
README shows: 1440x900 for desktop and 390x844 for a phone. The browser
registers an account, adds two products, checks out with the sandbox card and
then signs in as the admin. Every file is a plain screenshot of the page at 1x,
with no frame, shadow or title added afterwards.

    BASE_URL=http://127.0.0.1:8000 \
    ADMIN_EMAIL=... ADMIN_PASSWORD=... python scripts/screenshots.py
"""

import os
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"

DESKTOP = {"width": 1440, "height": 900}
MOBILE = {"width": 390, "height": 844}


def wait_for_server(timeout=30):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"{BASE}/api/v1/health", timeout=1)
            return
        except Exception:
            time.sleep(0.3)
    raise SystemExit(f"no server at {BASE}")


def show_cursor(page, x, y):
    """Put the mouse on the page and ask Chrome to draw the cursor.

    Screenshots do not include the operating system pointer, so without this a
    capture looks like a page nobody is holding. Emulation.setCursorOverride is
    what DevTools screencasts use; if this Chrome build refuses it we still move
    the mouse, which leaves the real hover state behind.
    """
    page.mouse.move(x, y)
    try:
        if not hasattr(page, "_cursor_session"):
            page._cursor_session = page.context.new_cdp_session(page)
            page._cursor_session.send("Emulation.setCursorOverride", {"cursor": "default"})
    except Exception as exc:  # pragma: no cover - depends on the browser build
        print("cursor overlay unavailable:", exc)


def shot(page, name, cursor=None, full=False):
    OUT.mkdir(parents=True, exist_ok=True)
    page.wait_for_timeout(350)
    if cursor:
        show_cursor(page, *cursor)
        page.wait_for_timeout(150)
    if full:
        # A sticky header is painted twice in a full-page capture: once at the
        # top and once where the viewport sat. Pin it for the length of the shot.
        # The app sends style-src 'self', so an injected <style> is refused;
        # touching the CSSOM directly is allowed and does the same job.
        page.evaluate("document.querySelector('.site-header').style.position = 'static'")
        page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
        page.evaluate("document.querySelector('.site-header').style.position = ''")
    else:
        page.screenshot(path=str(OUT / f"{name}.png"), full_page=False)
    print("captured", name)


def main():
    wait_for_server()
    stamp = str(int(time.time()))
    customer_email = f"layla.{stamp}@example.com"
    customer_password = "correct-horse-battery"

    with sync_playwright() as p:
        browser = p.chromium.launch()

        ctx = browser.new_context(viewport=DESKTOP, device_scale_factor=1)
        page = ctx.new_page()

        page.goto(f"{BASE}/")
        shot(page, "01-home-desktop", cursor=(980, 640))

        page.goto(f"{BASE}/products")
        shot(page, "02-catalogue-desktop", full=True)

        # Typed into the search box, not put there through the URL.
        page.goto(f"{BASE}/products")
        page.click("input[name=q]")
        page.type("input[name=q]", "lamp", delay=90)
        page.keyboard.press("Enter")
        page.wait_for_load_state("networkidle")
        page.select_option("select[name=sort]", "price-asc")
        page.wait_for_load_state("networkidle")
        shot(page, "03-catalogue-search-desktop", cursor=(430, 232))

        page.goto(f"{BASE}/product/halo-over-ear-headphones")
        shot(page, "04-product-desktop", cursor=(1010, 520))

        page.goto(f"{BASE}/product/halo-over-ear-headphones")
        page.wait_for_timeout(300)
        page.evaluate("window.scrollTo(0, document.getElementById('reviews').getBoundingClientRect().top + window.scrollY - 90)")
        shot(page, "05-product-reviews-desktop", cursor=(240, 300))

        # A real account, a real bag, a real order.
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
        page.goto(f"{BASE}/cart")
        shot(page, "06-cart-desktop", cursor=(1050, 300))

        page.goto(f"{BASE}/checkout")
        page.fill("input[name=name]", "Layla Hassan")
        page.fill("input[name=line1]", "14 Sharia 26 July")
        page.fill("input[name=city]", "Cairo")
        page.fill("input[name=postal]", "11511")
        page.fill("input[name=country]", "Egypt")
        page.click("[data-fill-test-card]")
        shot(page, "07-checkout-desktop", cursor=(690, 470))
        page.click(".summary button[type=submit]")
        page.wait_for_load_state("networkidle")
        order_url = page.url
        shot(page, "08-order-confirmation-desktop", cursor=(700, 560))

        page.goto(f"{BASE}/account/orders")
        shot(page, "09-account-orders-desktop", cursor=(640, 330))

        page.goto(f"{BASE}/contact")
        shot(page, "10-contact-desktop", cursor=(700, 420))

        page.goto(f"{BASE}/about")
        shot(page, "11-about-desktop")

        page.goto(f"{BASE}/returns")
        shot(page, "12-returns-desktop")

        # Phone, 390x844, same browser, no device frame.
        mobile = browser.new_context(viewport=MOBILE, device_scale_factor=1)
        mpage = mobile.new_page()
        mpage.goto(f"{BASE}/")
        shot(mpage, "18-home-mobile", cursor=(210, 700))
        mpage.goto(f"{BASE}/products")
        shot(mpage, "19-catalogue-mobile", cursor=(190, 520))
        mpage.goto(f"{BASE}/product/slate-mechanical-keyboard")
        shot(mpage, "20-product-mobile", cursor=(280, 800))

        if ADMIN_EMAIL and ADMIN_PASSWORD:
            actx = browser.new_context(viewport=DESKTOP, device_scale_factor=1)
            apage = actx.new_page()
            apage.goto(f"{BASE}/login")
            apage.fill("input[name=email]", ADMIN_EMAIL)
            apage.fill("input[name=password]", ADMIN_PASSWORD)
            apage.click("button[type=submit]")
            apage.wait_for_load_state("networkidle")
            apage.goto(f"{BASE}/admin/")
            shot(apage, "13-admin-overview-desktop", cursor=(700, 300), full=True)
            apage.goto(f"{BASE}/admin/products")
            shot(apage, "14-admin-products-desktop", cursor=(700, 380))
            apage.goto(f"{BASE}/admin/orders")
            shot(apage, "15-admin-orders-desktop", cursor=(560, 420))
            apage.goto(order_url.replace("/orders/", "/admin/orders/"))
            shot(apage, "16-admin-order-desktop", cursor=(1090, 430))
            apage.goto(f"{BASE}/admin/messages")
            shot(apage, "17-admin-messages-desktop", cursor=(1000, 300))
        else:
            print("ADMIN_EMAIL / ADMIN_PASSWORD not set, skipped admin screenshots")

        browser.close()
    print("done")


if __name__ == "__main__":
    main()
