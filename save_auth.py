import asyncio, os
from playwright.async_api import async_playwright
from dotenv import load_dotenv

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()


        load_dotenv()
        BASE_URL = os.getenv("BASE_URL")


        await page.goto(BASE_URL)

        print("Please log in to your account in the browser window.")
        print("After you have successfully logged in, press Enter in this terminal.")
        
        input()

        await context.storage_state(path="auth_state.json")
        print("Authentication state saved to 'auth_state.json'")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
