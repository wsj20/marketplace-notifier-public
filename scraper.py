import datetime, time, json, os, asyncio, logging

from dotenv import load_dotenv
from playwright.async_api import async_playwright, Playwright
from rich import print
from pathlib import Path
from notify import send_telegram_notification

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_FILE = SCRIPT_DIR / "scraped_data.json"
AUTH_FILE = SCRIPT_DIR / "auth_state.json"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log"), # Log to a file
        logging.StreamHandler() # Also print to the console
    ]
)

#JSON Helper Functions:
def load_data(file_path=DATA_FILE):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_data(data, file_path=DATA_FILE):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


#Main Func
async def run(playwright: Playwright):
    load_dotenv()
    page_url = os.getenv("PAGE_URL")
    main_locator = os.getenv("MAIN_LOCATOR")
    base_url = os.getenv("BASE_URL")

    if not AUTH_FILE.exists():
        logging.error("Authentication file 'auth_state.json' not found.")
        logging.error("Please run 'python save_auth.py' first.")
        return

    chrome = playwright.chromium
    browser = await chrome.launch(headless=True)
    context = await browser.new_context(storage_state=AUTH_FILE)
    page = await context.new_page()

    '''
    await page.route("**/*", lambda route: route.abort() 
    if route.request.resource_type in {"image", "stylesheet", "font"} 
    else route.continue_()
    )
    '''

    all_data_from_file = load_data()

    retention_period = datetime.timedelta(days=30)
    cutoff_date = datetime.datetime.now() - retention_period

    recent_items = []
    for item in all_data_from_file:
        item_timestamp = datetime.datetime.fromisoformat(item['scraped_at'])
        if item_timestamp > cutoff_date:
            recent_items.append(item)

    seen_items = {(item['title'], item['price']) for item in recent_items}
    print(f"Loaded {len(seen_items)} previously scraped title/price combos from JSON file.")

    cycle_counter = 0
    max_cycles = 288

    while cycle_counter < max_cycles:
        cycle_counter +=1
        logging.info(f"--- Starting cycle {cycle_counter}/{max_cycles} ---")

        try:
            await page.goto(page_url, wait_until='domcontentloaded')

            new_items = []

            listings_on_page = await page.locator(main_locator).all()
            listings_on_page = listings_on_page[:20] # first 20, otherwise have to scroll to load more..
            logging.info(f"Found {len(listings_on_page)} listings on page.")
        
            for link in listings_on_page:
                await page.wait_for_selector(f"{main_locator}[href]")
                url = await link.get_attribute("href")
                full_url = base_url + url

                try:
                    price = await link.locator('span:has-text("£")').first.inner_text()
                except Exception:
                    try:
                        price = await link.locator('span:has-text("$")').first.inner_text()
                    except Exception:
                        price = "Price not given"
                        logging.info(f"ITEM PRICE: {price}")

                title = await link.locator("span[style*='line-clamp']").first.inner_text()

                if (title, price) in seen_items:
                    logging.info(f"Item aready seen: {title} - {price}")
                    continue
                
                location = await link.locator("div:nth-child(3) span").first.inner_text()
                logging.info(f"ITEM LOCATION: {location}")

                listing_data = {
                    "scraped_at": datetime.datetime.now().isoformat(),
                    "title": title,
                    "price": price,
                    "location": location,
                    "url": full_url
                }

                new_items.append(listing_data)
                seen_items.add((title, price))

                await send_telegram_notification(listing_data)

            if new_items:
                logging.info(f"Found {len(new_items)} new listings this cycle. Saving to JSON...")
                recent_items.extend(new_items)
                save_data(recent_items)
            else:
                logging.info("No new listings found this cycle.")

            logging.info(f"Cycle complete. Waiting for 5 minutes...")
            await asyncio.sleep(480)
    
        except Exception as e:
            logging.error(f"An error occurred in cycle {cycle_counter}: {e}")
            logging.info("Waiting for 5 minutes before retrying.")
            await asyncio.sleep(300)
        
    logging.info("Reached max cycles. Exiting to allow for a clean restart.")

async def main():
    async with async_playwright() as playwright:
        await run(playwright)

if __name__ == "__main__":
    asyncio.run(main())

