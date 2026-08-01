from supabase import create_client, Client

import telegram as tg
import string
import random

import asyncio
import time

import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_API")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def promo_gen():

    digits_1 = "PROMO" #Первая часть
    digits_2 = ''.join(random.choices(string.digits, k=5)) #Вторая часть

    promo_code = digits_1 + "-" + digits_2

    promo_discount = random.randint(5, 15)

    return promo_code, promo_discount

def send_promo():

    response = (
        supabase.table("SamoKassaUSERS")
        .select("*", count="exact")
.       not_.is_("telegram_uid", "null") 
        .execute()
    )

    users_list = response.data

    # 2. Получаем общее количество
    telegram_users_count = response.count

    print(f"Найдено пользователей: {telegram_users_count}")

    i = 0
    while i < len(users_list):

        promo_code_for_user, promo_discount_for_user = promo_gen()

        print(f"[DEBUG] Юзер №{i} | Имя: {users_list[i].get("user_name")}(ID: {users_list[i].get("uid")}) | Telegram UID: {users_list[i].get("telegram_uid")}")
        print(f"[DEBUG] Промокод {promo_code_for_user} на скидку {promo_discount_for_user}% отправлен на TelegramUID {users_list[i].get("telegram_uid")}")

        promo_save(promo_code_for_user, promo_discount_for_user, users_list[i].get("telegram_uid"))

        tg.send_push_notification(users_list[i].get("telegram_uid"), f'Здравствуйте, {users_list[i].get("user_name")}!\nПредоставляем вам промо-код {promo_code_for_user} на скидку {promo_discount_for_user}%.')

        print("-------------------------------------")

        i += 1

def promo_save(promo, discount, telegram_uid):

    data = {
        "promo_code": promo,
        "promo_discount": discount,
        "telegram_uid": telegram_uid,
        "promo_is_used": "Нет"
    }

    response = supabase.table("SamoKassaPROMO").insert(data).execute()

    print(f"[DEBUG] Промо-код {promo} успешно зарагестрирован!")
    

while True:
    send_promo()
    time.sleep(7200)