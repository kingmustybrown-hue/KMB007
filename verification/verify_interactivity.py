import asyncio
from playwright.async_api import async_playwright
import os

async def verify_interactivity():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()

        # Load the local HTML file
        path = os.path.abspath("index.html")
        await page.goto(f"file://{path}")

        print("Verifying map pin interactivity...")

        # Check initial state of detail panel
        detail_panel = page.locator(".detail-panel")
        await expect_to_contain(detail_panel, "Select a polling unit")

        # Click the first map pin (PU-001)
        pins = page.locator(".map-pin")
        first_pin = pins.nth(0)
        await first_pin.click()

        # Verify detail panel updated
        await expect_to_contain(detail_panel, "PU-001")
        await expect_to_contain(detail_panel, "City Center Open Space")
        await expect_to_contain(detail_panel, "Garki")

        # Check if pin is active
        is_active = await first_pin.evaluate("node => node.classList.contains('active')")
        print(f"Pin active state: {is_active}")

        # Click another pin (PU-014)
        second_pin = pins.nth(1)
        await second_pin.click()

        # Verify detail panel updated again
        await expect_to_contain(detail_panel, "PU-014")
        await expect_to_contain(detail_panel, "Primary School Area 2")

        # Verify first pin is no longer active
        is_first_active = await first_pin.evaluate("node => node.classList.contains('active')")
        print(f"First pin active state after second click: {is_first_active}")

        # Mobile toggle test
        print("Verifying mobile menu toggle...")
        await page.set_viewport_size({"width": 375, "height": 667})

        nav_links = page.locator("#nav-links")
        toggle = page.locator("#mobile-toggle")

        # Should be hidden initially (via CSS display: none in media query)
        # Note: Playwright's is_visible() might return true if it's in the DOM but hidden by CSS
        # but here we used display: none; which should make it not visible.
        is_visible_before = await nav_links.is_visible()
        print(f"Nav links visible before toggle: {is_visible_before}")

        await toggle.click()
        await page.wait_for_timeout(500) # wait for transition if any
        is_visible_after = await nav_links.is_visible()
        print(f"Nav links visible after toggle: {is_visible_after}")

        # Capture screenshot of interactive state
        await page.screenshot(path="verification/screenshots/interactive_state.png")

        await browser.close()

async def expect_to_contain(locator, text):
    content = await locator.inner_text()
    if text in content:
        print(f"PASS: Found '{text}'")
    else:
        print(f"FAIL: Did not find '{text}' in '{content}'")

if __name__ == "__main__":
    asyncio.run(verify_interactivity())
