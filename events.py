from supabase import create_client, Client

import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_API")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

class event:
    def __init__(self, event_name, event_id, event_discount, event_status, event_req, screen_discount):
        self.event_name = event_name #Назваие ивента
        self.event_id = event_id #ID ивента
        self.event_discount = event_discount #Процент скидки
        self.event_status = event_status #Статус (активен или нет)     
        self.event_req = event_req #Требования для получения скидки
        self.screen_discount = screen_discount

sale_15 = event(event_name="Безумная распродажа", event_id=0, event_discount=0.85, screen_discount = 30, event_status=False, event_req=300)
fire_bonus = event(event_name="Горячие бонусы", event_id=1, event_discount=1.15, screen_discount = 15, event_status=False, event_req=250)

events_list = [sale_15, fire_bonus]

def event_action(event_id, action):

    response = (
        supabase.table("SamoKassaEVENTS")
        .select("*")
        .eq("event_id", int(event_id))
        .execute()
    )
    
    events = response.data

    if events:
        event_now = events[0]

    if not events:
        print(f"Ивент с ID {event_id} не найден.")
        return False        

    if action == "check":

        if event_now.get("event_status") == "Активен":
            return True

        elif event_now.get("event_status") == "Неактивен":
            return False

        else:
            return False       