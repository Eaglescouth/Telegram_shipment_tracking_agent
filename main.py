import os
import json
import asyncio
from telegram import Bot
from dotenv import load_dotenv
from gmail_auth import authenticate_gmail
from gmail_parser import fetch_shipping_emails

# Load environment variables
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
STATE_FILE = 'processed_ids.json'


def load_processed_ids():
    if not os.path.exists(STATE_FILE):
        return set()
    with open(STATE_FILE, 'r') as f:
        return set(json.load(f))


def save_processed_ids(processed_ids):
    with open(STATE_FILE, 'w') as f:
        json.dump(list(processed_ids), f)


async def send_telegram_alert(bot, chat_id, subject, snippet, tracking_number=None):
    """Formats and sends the HTML message to Telegram."""
    message = (
        f"📦 <b>New Shipping Update!</b>\n\n"
        f"<b>Subject:</b> {subject}\n"
        f"<b>Snippet:</b> {snippet}"
    )

    if tracking_number:
        message += (
            f"\n\n🔗 <a href=\"https://www.royalmail.com/track-your-item#/tracking-results/{tracking_number}\">"
            f"Track on Royal Mail: {tracking_number}</a>"
        )

    await bot.send_message(chat_id=chat_id, text=message, parse_mode='HTML')


async def main():
    """The main orchestrator function."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Error: Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in .env file.")
        return

    print("Authenticating with Gmail...")
    service = authenticate_gmail()

    print("Fetching shipping emails...")
    emails = fetch_shipping_emails(service)

    if not emails:
        print("No shipping emails found. Nothing to send.")
        return

    processed_ids = load_processed_ids()
    print(f"Found {len(emails)} email(s). Sending Telegram alerts...")
    bot = Bot(token=TELEGRAM_BOT_TOKEN)

    for email in emails:
        if email['id'] in processed_ids:
            print(f"  Skipped (already sent): {email['subject']}")
            continue
        await send_telegram_alert(bot, TELEGRAM_CHAT_ID, email['subject'], email['snippet'], email.get('tracking_number'))
        processed_ids.add(email['id'])
        save_processed_ids(processed_ids)
        print(f"  Sent: {email['subject']}")

    print("Done.")


if __name__ == '__main__':
    asyncio.run(main())

    