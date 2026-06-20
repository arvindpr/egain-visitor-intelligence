"""Keep the Streamlit Community Cloud app awake by visiting it with a real browser.
A plain HTTP request returns 200 but does NOT wake a sleeping Streamlit app — it
serves a static shell — so we load the page in headless Chromium and click the
'Yes, get this app back up!' button if the app was asleep. Run by GitHub Actions.
"""
import os
from playwright.sync_api import sync_playwright

URL = os.environ["APP_URL"]

with sync_playwright() as p:
    page = p.chromium.launch().new_page()
    page.goto(URL, wait_until="networkidle", timeout=90000)
    try:  # click the wake button if the app was sleeping
        page.get_by_text("get this app back up", exact=False).click(timeout=8000)
        page.wait_for_timeout(20000)
        print("Woke a sleeping app.")
    except Exception:
        print("App already awake.")
    page.context.browser.close()
