import gspread
from oauth2client.service_account import ServiceAccountCredentials
import random
from datetime import datetime
import sys
import string

import telegram

scopes = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scopes)
client = gspread.authorize(creds)

def discount_card_validation(account_id):
    sheet = client.open("SamoKassaDISCOUNTS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    search_value = str(account_id).strip()
    discount_card_is_valid = False

    # Перебираем строки таблицы
    for row in all_rows:
        if not row:
            continue

        # UID лежит во 2-м столбце (B -> row[1])
        card_uid = row[1].strip() if len(row) > 1 else ""

        if card_uid == search_value:
            # Номер карты лежит в 1-м столбце (A -> row[0])
            discount_card_value = row[0].strip() if len(row) > 0 else ""
            
            # Покупки лежат в 4-м столбце (D -> row[3])
            buys_value = row[3].strip() if len(row) > 3 else "0"

            if discount_card_value:
                discount_card_is_valid = True

                global user_discount_card_in_session, user_bonus_in_session
                main.user_discount_card_in_session = discount_card_value
                main.user_bonus_in_session = buys_value

                # ВОТ ЗДЕСЬ ЯВНО ВОЗВРАЩАЕМ True!
                return discount_card_is_valid

            break  # Нашли UID, но карта пустая — выходим

    # Если ничего не нашли или карта пустая — возвращаем False
    return discount_card_is_valid

def discount_card_operation(account_id):
    sheet = client.open("SamoKassaDISCOUNTS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    search_value = str(account_id).strip()
    operation_is_done = False

    for row_index, row in enumerate(all_rows, start=1):
        if not row:
            continue

        # ВАЖНО: UID (ID аккаунта) находится во 2-м столбце (Колонка B -> row[1])
        card_uid = row[1].strip() if len(row) > 1 else ""

        if card_uid == search_value:
            # Кол-во покупок лежит в 4-м столбце (Колонка D -> row[3])
            buys_raw = row[3].strip() if len(row) > 3 else "0"

            try:
                # Преобразуем текущие покупки в число
                buys_value = int(buys_raw) if buys_raw.isdigit() else 0
                new_buys_value = buys_value + 1

                sheet.update_cell(row_index, 4, new_buys_value)

                global user_bonus_in_session
                main.user_bonus_in_session = new_buys_value
                
                operation_is_done = True
                print(f"Успешно! Количество покупок для UID {account_id} теперь: {new_buys_value}")
                print(f"Текущий счетчик покупок для сессии: {user_bonus_in_session}")
                
            except Exception as e:
                print(f"Ошибка при обновлении покупок: {e}")

            break 

    if not operation_is_done:
        print(f"Аккаунт с UID {account_id} не найден в таблице DISCOUNTS.")

    return operation_is_done

def user_discount_gen():
    digits_1 = ''.join(random.choices(string.digits, k=3)) #Первая часть
    digits_2 = ''.join(random.choices(string.digits, k=3)) #Вторая часть
    # Собираем по шаблону XXX-XXX
    return f"{digits_1}-{digits_2}"

def user_discount_create(account_id):
    sheet = client.open("SamoKassaDISCOUNTS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    search_value = str(account_id).strip()
    account_found = False

    # 1. Проверяем, существует ли УЖЕ запись для этого account_id
    for row in all_rows:
        if row and row[1].strip() == search_value:
            account_found = True
            # Забираем номер существующей карты (если она во 2-м столбце)
            existing_card = row[0].strip() if len(row) > 1 else "Неизвестно"
            print(f"У вас уже есть скидочная карта: {existing_card}")

            main.user_info()
            return False  # Выходим, так как создавать дубликат не нужно
        

    # 2. Если аккаунт НЕ найден — создаём новую запись!
    if not account_found:
        try:
            date_now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            discount_card_number = user_discount_gen()

            # Добавляем новую строку [ID, Номер карты, Дата, Баланс/Скидка]
            sheet.append_row([discount_card_number, account_id, date_now, "0"])

            global user_discount_card_in_session
            main.user_discount_card_in_session = discount_card_number

            print(f"Скидочная карта успешно создана! Номер: {discount_card_number}")

            main.user_info()
            return True

        except Exception as e:
            print(f"Ошибка при создании карты: {e}")

            main.user_info()
            return False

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