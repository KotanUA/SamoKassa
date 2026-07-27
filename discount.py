import gspread
from oauth2client.service_account import ServiceAccountCredentials
import random
from datetime import datetime
import sys
import string

import telegram

from supabase import create_client, Client

import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_API")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def discount_card_validation(account_id):

    main = sys.modules['__main__']

    response = (
        supabase.table("SamoKassaDISCOUNTS")
        .select("*")
        .eq("uid", account_id)
        .execute()
    )
    
    discount_card_info = response.data

    if discount_card_info:
        user_discount_card = discount_card_info[0]

        global user_discount_card_in_session, user_bonus_in_session
        main.user_discount_card_in_session = user_discount_card.get("discount_card_number")
        main.user_bonus_in_session = user_discount_card.get("bonus_value")

        return True

    else:
        return False   

def user_discount_gen():
    digits_1 = ''.join(random.choices(string.digits, k=3)) #Первая часть
    digits_2 = ''.join(random.choices(string.digits, k=3)) #Вторая часть
    # Собираем по шаблону XXX-XXX
    return f"{digits_1}-{digits_2}"

def user_discount_create(account_id):

    main = sys.modules['__main__']

    response = (
        supabase.table("SamoKassaDISCOUNTS")
        .select("*")
        .eq("uid", account_id)
        .execute()
    )
    
    discount_card_create_info = response.data

    

    if discount_card_create_info:

        user_discount_card = discount_card_create_info[0]
        print(f"У вас уже есть скидочная карта {user_discount_card.get("discount_card_number")}")

        return False

    else:

        try:

            gen_discount_card_number = user_discount_gen()

            data = {
                "uid": account_id,
                "discount_card_number": gen_discount_card_number,
                "bonus_value": 0
                }
            
            response = supabase.table("SamoKassaDISCOUNTS").insert(data).execute()  

            print(f"Благодорим за регестрацию карты магазина! Ваша карта: {gen_discount_card_number}.")

            global user_discount_card_in_session, user_bonus_in_session
            main.user_discount_card_in_session = gen_discount_card_number
            main.user_bonus_in_session = 0
            
            return True

        except Exception as e:
            print(f"Ошибка при записи: {e}")      


def discountcard_bonus_action(action, account_id, bonus_value):
    sheet = client.open("SamoKassaDISCOUNTS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    search_value = str(account_id).strip()
    account_found = False

    for row_index, row in enumerate(all_rows, start=1):
        if row and row[1].strip() == search_value:
            account_found = True

            if action == "add":
                sheet.update_cell(row_index, 4, bonus_value)
                print(f"{bonus_value} успешно начислено пользователю {account_id}!")

                if main.user_telegram_uid_in_session != "0":

                    if main.user_subcribe_status_in_session:
                        telegram.send_push_notification(main.user_telegram_uid_in_session, f"Здравствуйте, {main.user_name_in_session}.\nВам было начислено {main.bonus_sum * 1.2:.0f} (+20% по подписке) бонусов за покупку.")

                    else:
                        telegram.send_push_notification(main.user_telegram_uid_in_session, f"Здравствуйте, {main.user_name_in_session}.\nВам было начислено {main.bonus_sum :.0f} бонусов за покупку.")
            elif action == "remove":
                sheet.update_cell(row_index, 4, bonus_value)
                print(f"{user_bonus_in_session} успешно списано пользователю {account_id}!") 

                if main.user_telegram_uid_in_session != "0" and user_bonus_in_session != "0":
                    telegram.send_push_notification(main.user_telegram_uid_in_session, f"Здравствуйте, {main.user_name_in_session}.\nУ Вас было списано {main.discount_card_discount:.0f} бонусов.")
 
            else:
                print("Неизвестное действие!")

            break    

    if not account_found:
        print(f"Скидочная карта не найдена у пользователя {account_id}")