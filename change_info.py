import time
import sys

import gspread
from oauth2client.service_account import ServiceAccountCredentials

import mono_api

import os
from dotenv import load_dotenv

load_dotenv()

from supabase import create_client, Client

SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_API")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def user_name_change(account_id, new_name):

    main = sys.modules['__main__']

    try:
        if not main.user_name_check(new_name): 

            global user_name_in_session

            response = (
                supabase.table("SamoKassaUSERS")
                .update({"user_name": new_name})
                .eq("uid", account_id)
                .execute()
                )

            main.user_name_in_session = new_name

            print(f"Имя успешно изменено! Новые имя: {new_name}")

            input("\nНажмите Enter, чтобы перейти в меню...")
            main.user_info()

        elif main.user_name_check(new_name):
            print("Имя занято! Введите другое имя.") 
            main.user_info()    
          
    except Exception as e:
        print(f"Ошибка записи: {e}")
                    

def user_password_change(account_id, new_password):

    main = sys.modules['__main__']

    password_is_change = False 

    global user_password_in_session

    try:
        response = (
            supabase.table("SamoKassaUSERS")
            .update({"user_password": new_password})
            .eq("uid", account_id)
            .execute()
            )

        main.user_password_in_session = new_password

        print(f"Пароль успешно изменен! Новый пароль: {new_password}")

        return True

    except Exception as e:
        print(f"Ошибка записи в базу: {e}")   

    input("\nНажмите Enter, чтобы перейти в меню...")

    main.user_info()

          
                        
            
def activate_2fa(account_id, session_id):


    main = sys.modules['__main__']


    global active_2fa_in_session, user_telegram_uid_in_session
    user_telegram_uid_in_session = main.user_telegram_uid_in_session

    if not main.active_2fa_in_session:
                    
        if user_telegram_uid_in_session == "0":
            print("Сначала привяжете телеграм.")

            main.user_info()

        else:     
            print("Подтвердите 2FA через телеграм.")
            main.send_2fa_request(user_telegram_uid_in_session, session_id)
                                            
            timeout = 30
            start_time = time.time()
            fa2_value = ""

            while time.time() - start_time < timeout:
                fa2_value = supabase.table("SamoKassaUSERS").select("2fa_status").eq("uid", account_id).execute()

                time.sleep(2)

                if fa2_value.data == "Подтвержден":
                        print("2FA успешно подтвержден.")

                        response = (
                            supabase.table("SamoKassaUSERS")
                            .update({"2fa_status": "Подтвержден"})
                            .eq("uid", account_id)
                            .execute()
                            )
                                
                        main.active_2fa_in_session = True

                        main.user_info()
                else:
                    print("2FA не подтвержден.")
                    main.user_info()


            else:
                print("2FA уже активен.")   

                main.user_info() 

def de_activate_2fa(account_id):

    main = sys.modules['__main__']


    global active_2fa_in_session
    if main.active_2fa_in_session:

        response = (
            supabase.table("SamoKassaUSERS")
            .update({"2fa_status": "Отключен"})
            .eq("uid", account_id)
            .execute()
            )

        print("2FA успешно отключен.")

        main.active_2fa_in_session = False

        main.user_info()

    else:
        print("2FA уже выключен.")    


def subcribe_activate(account_id, subscribe_id, status):

    try:
        data = {
            "uid": account_id,
            "sub_id": subscribe_id,
            "sub_status": status
        }
        
        response = supabase.table("SamoKassaPREMIUM").insert(data).execute()
        print(f"Подписка успешно подключена к аккаунту {account_id}!")

        return True

    except Exception as e:
        print(f"Ошибка при валидации подписки: {e}")
        return False

def subcribe_de_activate(account_id):
    try:

        response = (
            supabase.table("SamoKassaPREMIUM")
            .select("*")
            .eq("uid", account_id)
            .execute()
        )
    
        sub = response.data

        if sub:
            print(f"Подписка 'SamoKassa PREMIUM' успешно отменена для {account_id}!")
            return True

        else:
            print(f"Аккаунт {account_id} не найден в базе подписок!")
            return False

    except Exception as e:
        print(f"Ошибка при обновлении: {e}")
        return False

def subcribe_validation(account_id):

    response = (
        supabase.table("SamoKassaPREMIUM")
        .select("sub_id")
        .eq("uid", account_id)
        .single()
        .execute()
    )
    
    users = response.data

    if users:
        sub_id = users["sub_id"]
    else:
        print("Пользователь не найден в базе PREMIUM.")
        return None    

    if mono_api.subcribe_mono_validation(sub_id):
            return True

    else:
        print("Подписка 'SamoKassa PREMIUM' не активна!") 

        return False
