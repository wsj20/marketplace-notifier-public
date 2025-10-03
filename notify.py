import os
import asyncio
from dotenv import load_dotenv
from telegram import Bot
from telegram.constants import ParseMode
from telegram.helpers import escape_markdown

async def send_telegram_notification(listing_data: dict):
    load_dotenv()
    TOKEN = os.getenv("TELEGRAM_TOKEN")
    CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

    if not TOKEN or not CHAT_ID:
        print("Error: TELEGRAM_TOKEN or TELEGRAM_CHAT_ID not found")
        return

    title = escape_markdown(listing_data['title'], version=2)
    price = escape_markdown(listing_data['price'], version=2)
    location = escape_markdown(listing_data['location'], version=2)
    url = listing_data['url']

    message = (
        f"*New Listing Found*\\!\n\n"
        f"*Title:* {title}\n"
        f"*Price:* {price}\n\n"
        f"*Location:* {location}\n\n"
        f"[View Listing]({url})"
    )

    bot = Bot(token=TOKEN)
    try:
        await bot.send_message(
            chat_id=CHAT_ID,
            text=message,
            parse_mode=ParseMode.MARKDOWN_V2,
            disable_web_page_preview=True
        )
        print(f"Notification sent for: {listing_data['title']}")
    except Exception as e:
        print(f"Failed to send Telegram notification: {e}")