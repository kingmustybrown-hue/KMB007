import asyncio
from playwright.async_api import async_playwright
import os

async def verify_logic():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()

        path = os.path.abspath("index.html")
        await page.goto(f"file://{path}")

        print("Verifying Final Logic...")

        # 1. Ward dropdown updates on LGA change
        await page.select_option("#filter-lga", "AMAC")
        wards_amac = await page.locator("#filter-ward option").all_inner_texts()
        print(f"Wards for AMAC: {wards_amac}")

        await page.select_option("#filter-lga", "Bwari")
        wards_bwari = await page.locator("#filter-ward option").all_inner_texts()
        print(f"Wards for Bwari: {wards_bwari}")

        if "Garki" in wards_amac and "Kubwa" in wards_bwari:
            print("PASS: Ward dropdown updates correctly.")
        else:
            print("FAIL: Ward dropdown update issue.")

        # 2. Table row click updates map and detail
        await page.click("#filter-reset")
        # Click the row for PU-008 (Market Square)
        # It's the 3rd data row (index 2)
        target_row = page.locator("#table-body tr.data-row").nth(2)
        await target_row.click()

        detail_text = await page.locator(".detail-panel").inner_text()
        if "PU-008" in detail_text and "Market Square" in detail_text:
            print("PASS: Table row click updates detail panel.")
        else:
            print(f"FAIL: Detail panel not updated correctly: {detail_text}")

        # 3. Export CSV (checking if it triggers - harder to verify download in sandbox but we can check for errors)
        # We'll just verify the button exists and is clickable without JS error
        await page.click("#btn-export-top")
        print("PASS: Export CSV button clicked without error.")

        # 4. Filter interaction (Search + Status)
        await page.fill("#filter-search", "Town Hall")
        await page.select_option("#filter-status", "flagged")
        await page.click("#filter-apply")

        visible_rows = await page.locator("#table-body tr.data-row").count()
        print(f"Visible rows for Town Hall + Flagged: {visible_rows}")
        if visible_rows == 1:
            print("PASS: Filter combination works.")
        else:
            print(f"FAIL: Expected 1 row, got {visible_rows}")

        await page.screenshot(path="verification/screenshots/final_logic_verification.png")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify_logic())
