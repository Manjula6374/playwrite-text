import json
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

LOGIN_URL = "https://example.com/login"
USERNAME = "your_username"
PASSWORD = "your_password"
AUTH_FILE = "auth.json"
OUTPUT_FILE = "products.json"

async def login_and_save_session(page, context):
    await page.goto(LOGIN_URL)
    await page.fill("input[name='username']", USERNAME)
    await page.fill("input[name='password']", PASSWORD)
    await page.click("button[type='submit']")
    await page.wait_for_load_state("networkidle")
    await context.storage_state(path=AUTH_FILE)

async def navigate_to_product_catalog(page):
    await page.hover("text=Data Tools")
    await page.hover("text=Inventory Management")
    await page.click("text=Product Catalog")
    await page.wait_for_selector("table")

async def extract_table_data(page):
    data = []
    while True:
        rows = await page.query_selector_all("table tbody tr")
        for row in rows:
            cells = await row.query_selector_all("td")
            values = [await cell.inner_text() for cell in cells]
            product = {
                "id": values[0],
                "name": values[1],
                "price": values[2],
                "stock": values[3],
            }
            data.append(product)
        next_button = await page.query_selector("button:has-text('Next')")
        if next_button and await next_button.is_enabled():
            await next_button.click()
            await page.wait_for_load_state("networkidle")
        else:
            break
    return data

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        if Path(AUTH_FILE).exists():
            context = await browser.new_context(storage_state=AUTH_FILE)
        else:
            context = await browser.new_context()
        page = await context.new_page()
        if not Path(AUTH_FILE).exists():
            await login_and_save_session(page, context)
        await navigate_to_product_catalog(page)
        products = await extract_table_data(page)
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(products, f, indent=4, ensure_ascii=False)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())