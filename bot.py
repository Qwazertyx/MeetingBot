from telethon.sync import TelegramClient
from telethon.tl.functions.contacts import ImportContactsRequest, DeleteContactsRequest
from telethon.tl.types import InputPhoneContact
from dotenv import load_dotenv
import os

# Replace with your own credentials
load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
SESSION_NAME = os.getenv("SESSION_NAME", "anon_session") 

def parse_message_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.read().splitlines()

    # Separate phone numbers and message body
    phone_numbers = []
    message_lines = []
    parsing_numbers = True

    for line in lines:
        if line.strip() == "" and parsing_numbers:
            parsing_numbers = False
            continue
        if parsing_numbers:
            phone_numbers.append(line.strip())
        else:
            message_lines.append(line)

    message = "\n".join(message_lines).strip()
    return phone_numbers, message

async def send_messages():
    phone_numbers, message = parse_message_file('message.txt')

    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()

    contacts = []
    for i, phone in enumerate(phone_numbers):
        contacts.append(InputPhoneContact(client_id=i, phone=phone, first_name='Temp', last_name='Contact'))

    result = await client(ImportContactsRequest(contacts))
    users = result.users

    for user in users:
        try:
            await client.send_message(user.id, message)
            print(f"✅ Message sent to {user.username or user.phone}")
        except Exception as e:
            print(f"❌ Failed to send message to {user.id}: {e}")

    # Optionally clean up the imported contacts
    await client(DeleteContactsRequest(id=[user.id for user in users]))

    await client.disconnect()

if __name__ == '__main__':
    import asyncio
    asyncio.run(send_messages())
