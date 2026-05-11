import asyncio
from playwright.async_api import async_playwright
import os

async def capture_desktop_interactive():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_viewport_size({"width": 1280, "height": 800})

        path = os.path.abspath("index.html")
        await page.goto(f"file://{path}")

        # Click a pin
        await page.locator(".map-pin").nth(0).click()

        # Screenshot
        await page.screenshot(path="verification/screenshots/desktop_interactive.png", full_page=True)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(capture_desktop_interactive())
