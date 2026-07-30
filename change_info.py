import time
import sys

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

    user_telegram_uid = str(main.user_telegram_uid_in_session)

    # 1. Проверяем, привязан ли Telegram
    if user_telegram_uid in ["0", "", "None"]:
        print("Сначала привяжите Telegram в настройках профиля!")
        return main.user_info()

    # 2. Переводим статус в Ожидает и отправляем запрос
    supabase.table("SamoKassaUSERS").update({"2fa_status": "Ожидает"}).eq("uid", account_id).execute()
    print("Подтвердите 2FA через Telegram...")
    
    main.send_2fa_request(user_telegram_uid, account_id, session_id)
                                    
    timeout = 30
    start_time = time.time()
    confirmed = False

    # 3. Цикл ожидания ответа из базы
    while time.time() - start_time < timeout:
        res = supabase.table("SamoKassaUSERS").select("2fa_status").eq("uid", account_id).execute()
        
        if res.data:
            current_status = res.data[0].get("2fa_status")
            if current_status == "Подтвержден":
                confirmed = True
                break
            elif current_status == "Отклонен":
                print("❌ Вход отклонен через Telegram.")
                break

        time.sleep(2)

    # 4. Обрабатываем результат после выхода из цикла
    if confirmed:
        print("2FA успешно подтвержден!")
        main.active_2fa_in_session = True
    else:
        print("Время ожидания истекло или запрос был отклонен.")
        supabase.table("SamoKassaUSERS").update({"2fa_status": "Отключен"}).eq("uid", account_id).execute()

    return main.user_info()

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
        .execute()
    )
    
    users = response.data

    if users:
        user = users[0]

        sub_id = user.get("sub_id")
    elif not users:
        print("Пользователь не найден в базе PREMIUM.")
        return False    

    if mono_api.subcribe_mono_validation(sub_id):
            return True

    else:
        print("Подписка 'SamoKassa PREMIUM' не активна!") 

        return False
