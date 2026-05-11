import asyncio
from playwright.async_api import async_playwright
import os

async def verify_filters():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()

        # Log console messages
        page.on("console", lambda msg: print(f"BROWSER LOG: {msg.text}"))

        path = os.path.abspath("index.html")
        await page.goto(f"file://{path}")

        print("Verifying filter functionality...")

        table_rows = page.locator("#table-body tr")

        # 1. Filter by LGA (AMAC)
        await page.select_option("#filter-lga", label="AMAC")
        await page.click("#filter-apply")

        amac_count = await table_rows.count()
        print(f"Count after filtering for AMAC: {amac_count}")

        # 2. Search for "Waterboard"
        await page.fill("#filter-search", "Waterboard")

        # Check values before applying
        lga_val = await page.eval_on_selector("#filter-lga", "el => el.value")
        search_val = await page.eval_on_selector("#filter-search", "el => el.value")
        print(f"Current filter state: LGA='{lga_val}', Search='{search_val}'")

        await page.click("#filter-apply")

        search_count = await table_rows.count()
        print(f"Count after searching for 'Waterboard' with LGA=AMAC: {search_count}")

        if search_count == 0:
            print("PASS: AMAC + Waterboard returned 0 results.")
        else:
            print(f"FAIL: AMAC + Waterboard returned {search_count} results.")
            for i in range(search_count):
                row_text = await table_rows.nth(i).inner_text()
                print(f"Result {i}: {row_text.replace('\t', ' | ')}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify_filters())
