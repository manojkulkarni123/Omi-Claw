import os
from dotenv import load_dotenv
from telethon import TelegramClient
import asyncio

# Load environment variables
load_dotenv()

API_ID = int(os.getenv("TELEGRAM_API_ID"))
API_HASH = os.getenv("TELEGRAM_API_HASH")
PHONE = os.getenv("TELEGRAM_PHONE")

async def main():
    client = TelegramClient('omi_session', API_ID, API_HASH)
    await client.connect()
    
    if not await client.is_user_authorized():
        await client.send_code_request(PHONE)
        code = input('Enter the code you received: ')
        await client.sign_in(PHONE, code)
    
    print("✅ Authentication successful!")
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
