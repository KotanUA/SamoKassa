import os
from dotenv import load_dotenv
import requests

load_dotenv()

def send_push_notification(telegram_uid: int, text: str):
    BOT_TOKEN = os.getenv("BOT_TOKEN") 
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": telegram_uid,
        "text": text,
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"Ошибка отправки пуша: {e}")
        return False