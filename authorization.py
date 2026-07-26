import time
import random
from datetime import datetime
import re
import sys

import gspread
from oauth2client.service_account import ServiceAccountCredentials

import emails
import change_info
import discount

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.prompt import Prompt, Confirm

scopes = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scopes)
client = gspread.authorize(creds)

def user_account_create(name, email, password):
    sheet = client.open("SamoKassaUSERS").sheet1

    main = sys.modules['__main__']

    try:
        date_now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        user_id_create = random.randint(1, 999)
        register_code = main.generate_random_code(7)

        emails.accaunt_create_mail(email, register_code, name)

        while True:
            user_input_code = Prompt.ask("[bold]Введите [bold yellow]код[/bold yellow] регистрации [/bold]")

            if user_input_code == register_code:
                #Если код верный - создаеться аккаунт
                sheet.append_row([name, user_id_create, email, password, date_now, "0000 0000 0000", "0", "Неактивна", "Отключен"])
                print(f"Аккаунт {name} успешно зарегистрирован! Ваш ID: {user_id_create}.")

                emails.welcome_mail(email, user_id_create, name, password)

                break
            else:
                print("Неверный код! Повторите попытку.\n")
    
    except Exception as e:
        print(f"Ошибка при записи: {e}")

def user_account_login(account_id):
    sheet = client.open("SamoKassaUSERS").sheet1
    search_value = str(account_id).strip()

    main = sys.modules['__main__']

    try:
        # Ищем совпадение строго в столбце B (индекс 2)
        cell = sheet.find(search_value, in_column=2)
    except gspread.exceptions.CellNotFound:
        print(f"ккаунт №{account_id} не найден в базе!")
        return False

    row_index = cell.row
    print(f"\nАккаунт №{account_id} найден в базе!")

    # Считываем данные строки
    row = sheet.row_values(row_index)

    name_value = row[0].strip() if len(row) > 0 else ""
    email_value = row[2].strip() if len(row) > 2 else ""
    password_value = row[3].strip() if len(row) > 3 else ""
    card_value = row[5].strip() if len(row) > 5 else ""
    telegram_uid_value = row[6].strip() if len(row) > 6 else "0"
    fa2_status = row[8].strip() if len(row) > 8 else "Отключен"

    if email_value and name_value and password_value:
        while True:
            user_password_input = Prompt.ask("[bold]Введите [bold yellow]пароль[/bold yellow] от аккаунта ([bold red]0 если забыли[/bold red]) [/bold]").strip()

            # --- СЦЕНАРИЙ 1: Забыл пароль ---
            if user_password_input == "0":
                global password_need_to_reset
                password_need_to_reset = True

                password_reset_code = main.generate_random_code(10)
                emails.password_reset_mail(email_value, password_reset_code, name_value)

                print("Код для восстановления отправлен на почту.")
                password_reset_code_input = Prompt.ask("[bold]Введите [bold blue]код[/bold blue] для восстановления [/bold]").strip()

                if password_reset_code_input == password_reset_code:
                    print("Код подтвержден! Меняем пароль...")
                    change_info.user_password_change(account_id, password_reset_code)
                    password_value = password_reset_code
                    user_password_input = password_reset_code
                else:
                    print("Неверный код восстановления! Попробуйте снова.")
                    continue

            try:
                # --- СЦЕНАРИЙ 2: Успешный ввод пароля ---
                if user_password_input == password_value:
                    global session_id
                    session_id = main.generate_random_code(5)

                    # Записываем активную сессию в колонку H (8)
                    sheet.update_cell(row_index, 8, f"Активна(ID: {session_id})")

                    if telegram_uid_value not in ["0", ""] and fa2_status not in ["Отключен"]:
                        global user_telegram_uid_in_session
                        user_telegram_uid_in_session = telegram_uid_value

                        # Перед запросом сбрасываем статус на "Ожидает", чтобы старый "Подтвержден" не сработал автоматически
                        sheet.update_cell(row_index, 9, "Ожидает")

                        print("Подтвердите вход в Telegram...")
                        main.send_2fa_request(user_telegram_uid_in_session, session_id)

                        timeout = 30
                        start_time = time.time()
                        confirmed = False

                        # Цикл ожидания подтверждения от бота (проверяем ячейку I9)
                        while time.time() - start_time < timeout:
                            current_fa2_val = str(sheet.cell(row_index, 9).value or "").strip()
                            if current_fa2_val == "Подтвержден":
                                confirmed = True
                                break
                            time.sleep(2)

                        if confirmed:
                            print("2FA успешно подтвержден!")
                            global active_2fa_in_session

                            main.active_2fa_in_session = True
                        else:
                            print("❌ Время ожидания 2FA истекло или вход отклонен. Вход отменен.")
                            # Очищаем сессию в таблице при неудаче
                            sheet.update_cell(row_index, 8, "Неактивна")
                            return False

                    if change_info.subcribe_validation(account_id):
                        main.user_subcribe_status_in_session = True

                    main.user_login_mail = email_value
                    main.user_is_authorized = True
                    main.user_id_in_session = account_id
                    main.user_mail_in_session = email_value
                    main.user_name_in_session = name_value
                    main.user_password_in_session = password_value
                    main.user_card_in_session = card_value

                    main.user_telegram_uid_in_session = telegram_uid_value

                    discount.discount_card_validation(main.user_id_in_session)
                    return True

                else:
                    print("Неверный пароль!")

            except Exception as e:
                print(e)        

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

    sheet = client.open("SamoKassaUSERS").sheet1
    search_value = str(target_id).strip()

    try:
        # СТРОГИЙ ПОИСК (Exact Match): ищет строго "58", а не "758" или "15:58"
        pattern = re.compile(fr"^{search_value}$")
        cell = sheet.find(pattern, in_column=2)
        
        row_index = cell.row

        # 1. Меняем статус сессии в колонке H (8)
        sheet.update_cell(row_index, 8, "Неактивна")

        # 2. Меняем статус 2FA в колонке I (9)
        if main.active_2fa_in_session:
            sheet.update_cell(row_index, 9, "Неактивен")
        else:
            sheet.update_cell(row_index, 9, "Отключен")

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