import os
import asyncio
from telegram import Bot
from telegram.error import TelegramError
from dotenv import load_dotenv

# Load secrets from the .env file
load_dotenv()

TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

async def main():
    if not TELEGRAM_TOKEN or not CHAT_ID:
        print("Error: Missing Telegram token or Chat ID in .env file.")
        return

    print("Connecting to Telegram...")
    bot = Bot(token=TELEGRAM_TOKEN)
    
    try:
        await bot.send_message(
            chat_id=CHAT_ID, 
            text="Hello! Your package tracker setup is successful. 📦"
        )
        print("✅ Message sent successfully!")
    except TelegramError as e:
        print(f"\n❌ Telegram API Error: {e.message}")
        print("-> If it says 'Chat not found', make sure you sent a message to your bot first!")
        print("-> If it says 'Unauthorized', your Bot Token in the .env file might be wrong.")

if __name__ == '__main__':
    asyncio.run(main())

    