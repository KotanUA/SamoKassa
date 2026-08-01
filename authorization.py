import time
import random
from datetime import datetime
import re
import sys

import emails
import change_info
import discount
import code_scan

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.prompt import Prompt, Confirm

from supabase import create_client, Client

import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_API")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def user_account_create(name, email, password):

    main = sys.modules['__main__']

    try:
        date_now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        user_id_create = random.randint(1, 999)
        register_code = main.generate_random_code(7)

        emails.accaunt_create_mail(email, register_code, name)

        while True:
            user_input_code = Prompt.ask("[bold]Введите [bold yellow]код[/bold yellow] регистрации [/bold]")

            if user_input_code == register_code:
                
                data = {
                    "user_name": name,
                    "user_email": email,
                    "uid": user_id_create,
                    "create_date": date_now,
                    "user_password": password,
                    "telegram_uid": 0,
                    "session_status": "Неактивна",
                    "2fa_status": "Отключен"
                }
                response = supabase.table("SamoKassaUSERS").insert(data).execute()

                print(f"Аккаунт {name} успешно зарегистрирован! Ваш ID: {user_id_create}.")

                emails.welcome_mail(email, user_id_create, name, password)

                break
            else:
                print("Неверный код! Повторите попытку.\n")
    
    except Exception as e:
        print(f"Ошибка при записи: {e}")

def user_account_login(account_id, user_choice):

    main = sys.modules['__main__']

    autorize_type_choice = str(user_choice)

    if autorize_type_choice == "1":

        user_password_input = int(Prompt.ask("[bold]Введите [bold yellow]пароль[/bold yellow] от аккаунта ([bold red]0 если забыли[/bold red]) [/bold]"))

        response = (
            supabase.table("SamoKassaUSERS")
            .select("*")
            .eq("uid", account_id)
            .eq("user_password", user_password_input)
            .execute()
        )
        
        users = response.data

        if users:
            print("Успешный вход!")
            user = users[0]

            global session_id
            session_id = main.generate_random_code(5)
 
        else:
            print("Неверный ID или пароль.")
            return None

    elif autorize_type_choice == "2":

        code_scan_id = code_scan.scan()

        response = (
            supabase.table("SamoKassaUSERS")
            .select("*")
            .eq("user_barcode_password", code_scan_id)
            .execute()
        )
        
        users = response.data

        if users:
            print("Успешный вход!")
            user = users[0]

            account_id = user.get("uid")
            user_password_input = user.get("user_password")
            session_id = main.generate_random_code(5)
        else:
            print("Неверный штрихкод!")
            return None        

    else:
        print("Неверный выбор!")
        return

    if user_password_input == 0:
        global password_need_to_reset
        password_need_to_reset = True

        password_reset_code = main.generate_random_code(10)
        emails.password_reset_mail(user.get("user_email"), password_reset_code, user.get("user_name"))

        while True:
            print("Код для восстановления отправлен на почту.")
            password_reset_code_input = Prompt.ask("[bold]Введите [bold blue]код[/bold blue] для восстановления [/bold]").strip()

            if password_reset_code_input == password_reset_code:
                print("Код подтвержден! Меняем пароль...")
                change_info.user_password_change(account_id, password_reset_code)
                user_password_input = password_reset_code

                break
            else:
                print("Неверный код восстановления! Попробуйте снова.")
                continue

    elif user:

        response = (
            supabase.table("SamoKassaUSERS")
            .update({"session_status": f"Активна({session_id})"})
            .eq("uid", account_id)
            .execute()
        )

        if user.get("telegram_uid") not in ["0", ""] and user.get("2fa_status") not in ["Отключен"]:
            global user_telegram_uid_in_session
            user_telegram_uid_in_session = user.get("telegram_uid")

            response = (
                supabase.table("SamoKassaUSERS")
                .update({"2fa_status": "Ожидает"})
                .eq("uid", account_id)
                .execute()
            )

            print("Подтвердите вход в Telegram...")
            main.send_2fa_request(user_telegram_uid_in_session, account_id, session_id)

            timeout = 30
            start_time = time.time()
            confirmed = False

            # 2. Цикл ТОЛЬКО опрашивает базу
            while time.time() - start_time < timeout:
                try:
                    res = supabase.table("SamoKassaUSERS").select("2fa_status").eq("uid", account_id).single().execute()
                    # Вытаскиваем конкретно поле 2fa_status из словаря .data
                    if res.data and res.data.get("2fa_status") == "Подтвержден":
                        confirmed = True
                        break
                    elif res.data and res.data.get("2fa_status") == "Отклонен":
                        break
                except Exception as e:
                    print(f"Ошибка запроса к БД: {e}")

                time.sleep(2)

            if confirmed:
                print("2FA успешно подтвержден!")
                main.active_2fa_in_session = True

                if change_info.subcribe_validation(account_id):
                    main.user_subcribe_status_in_session = True

                main.user_login_mail = user.get("user_email")
                main.user_is_authorized = True
                main.user_id_in_session = account_id
                main.user_mail_in_session = user.get("user_email")
                main.user_name_in_session = user.get("user_name")
                main.user_password_in_session = user.get("user_password")

                main.user_telegram_uid_in_session = user.get("telegram_uid")

                discount.discount_card_validation(main.user_id_in_session)
                return True

            else:
                print("Время ожидания 2FA истекло или вход отклонен. Вход отменен.")
                
                supabase.table("SamoKassaUSERS").update({
                    "session_status": "Неактивна",
                    "2fa_status": "Отключен" # Сбрасываем статус
                }).eq("uid", account_id).execute()

        if change_info.subcribe_validation(account_id):
            main.user_subcribe_status_in_session = True

        else:
            main.user_subcribe_status_in_session = False
        main.user_login_mail = user.get("user_email")
        main.user_is_authorized = True
        main.user_id_in_session = account_id
        main.user_mail_in_session = user.get("user_email")
        main.user_name_in_session = user.get("user_name")
        main.user_password_in_session = user.get("user_password")

        main.user_telegram_uid_in_session = user.get("telegram_uid")

        discount.discount_card_validation(main.user_id_in_session)
        return True

    else:
        print("Неверный пароль!")

    return False

def user_account_unlogin(account_id):

    main = sys.modules['__main__']

    global user_id_in_session, user_is_authorized, active_2fa_in_session
    global user_name_in_session, user_mail_in_session, user_card_in_session
    global user_discount_card_in_session, user_telegram_uid_in_session

    # Определяем ID для выхода
    target_id = account_id if account_id is not None and account_id != 0 else main.user_id_in_session

    if str(target_id) in ["0", "0000", ""]:
        print("❌ Ошибка: Нет активного ID для выхода!")
        return False

    try:
        
        response = (
            supabase.table("SamoKassaUSERS")
            .update({"session_status": "Неактивна"})
            .eq("uid", target_id)
            .execute()
        )

        if main.active_2fa_in_session:

            response = (
                supabase.table("SamoKassaUSERS")
                .update({"session_status": "Неактивен"})
                .eq("uid", account_id)
                .execute()
            )

        else:
            response = (
                supabase.table("SamoKassaUSERS")
                .update({"session_status": "Отключен"})
                .eq("uid", account_id)
                .execute()
            )

        print(f"Успешный выход из аккаунта ID {target_id}.")

    except Exception as e:
        print(f"Ошибка при выходе из аккаунта ID {target_id}: {e}")

    # 3. Полный сброс локальной сессии
    main.user_is_authorized = False
    main.user_id_in_session = 0
    main.user_name_in_session = ""
    main.user_mail_in_session = ""
    main.user_card_in_session = "0000 0000 0000"
    main.user_discount_card_in_session = "0000 0000"
    main.user_telegram_uid_in_session = "0"
    main.active_2fa_in_session = False
    main.user_subcribe_status_in_session = False
    main.user_bonus_in_session = 0

    return True