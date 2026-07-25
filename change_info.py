import time
import sys

import gspread
from oauth2client.service_account import ServiceAccountCredentials

import mono_api

scopes = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scopes)
client = gspread.authorize(creds)

def user_name_change(account_id, new_name):
    sheet = client.open("SamoKassaUSERS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(account_id).strip()
    
    account_found = False # Флаг: нашли ли мы заказ вообще?

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                account_found = True # Отмечаем, что заказ аккаунт найден
                
                # Проверяем колонку справа
                if col_index + 1 < len(row):
                    email_value = row[col_index + 1].strip()

                if col_index - 1 < len(row):
                    name_value = row[col_index - 1].strip()

                    if email_value and name_value: 
                        try:
                            if not main.user_name_check(new_name): 

                                global user_name_in_session

                                sheet.update_cell(row_index, 1, new_name)

                                main.user_name_in_session = new_name

                                print(f"Имя успешно изменено! Новые имя: {new_name}")

                                input("\nНажмите Enter, чтобы перейти в меню...")
                                main.user_info()

                            elif main.user_name_check(new_name):
                                print("Имя занято! Введите другое имя.") 
                                main.user_info()    
          
                        except ValueError:
                            print(f"❌ Ошибка: Не удалось распарсить ячейку. Содержимое: '{email_value}'")
                else:
                    print("❌ Ошибка: Соседняя ячейка справа пустая!")
                        
                        # Так как аккаунт найден, прерываем внутренний цикл
                break 
            
            # Если во внутреннем цикле флаг сработал, выходим и из внешнего цикла тоже
        if account_found:
            break

    return account_found

def user_password_change(account_id, new_password):
    sheet = client.open("SamoKassaUSERS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(account_id).strip()
    
    password_is_change = False # Флаг: нашли ли мы заказ вообще?

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                account_found = True # Отмечаем, что заказ аккаунт найден
                
                # Проверяем колонку справа
                if col_index + 1 < len(row):
                    email_value = row[col_index + 1].strip()

                    if col_index + 2 < len(row):
                        password_value = row[col_index + 2].strip()    

                        if email_value and password_value: 
                            try:

                                global user_password_in_session

                                sheet.update_cell(row_index, 4, new_password)

                                main.user_password_in_session = new_password

                                print(f"Пароль успешно изменен! Новый пароль: {new_password}")

                                password_is_change = True

                                input("\nНажмите Enter, чтобы перейти в меню...")

                                main.menu()
          
                            except ValueError:
                                print(f"❌ Ошибка: Не удалось распарсить ячейку. Содержимое: '{email_value}'")
                    else:
                        print("❌ Ошибка: Соседняя ячейка справа пустая!")
                        
                        # Так как аккаунт найден, прерываем внутренний цикл
                    break 
            
            # Если во внутреннем цикле флаг сработал, выходим и из внешнего цикла тоже
        if password_is_change:
            break

    return password_is_change

def user_card_link(account_id, card_number):
    sheet = client.open("SamoKassaUSERS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']
    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(account_id).strip()
    
    account_found = False # Флаг: нашли ли мы заказ вообще?

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                account_found = True # Отмечаем, что заказ аккаунт найден
                
                # Проверяем колонку справа
                if col_index + 1 < len(row):
                    email_value = row[col_index + 1].strip()

                    if col_index + 4 < len(row):
                        card_value = row[col_index + 4].strip()    

                        if email_value: 
                            try:

                                global user_card_in_session

                                sheet.update_cell(row_index, 6, card_number)

                                main.user_card_in_session = card_number

                                print(f"Карта успешно привязана! Номер карты: {card_number}")

                                input("\nНажмите Enter, чтобы перейти в меню...")
                                main.user_info() 
          
                            except ValueError:
                                print(f"Ошибка: Не удалось распарсить ячейку. Содержимое: '{email_value}'")
                    else:
                        print("Ошибка: Соседняя ячейка справа пустая!")
                        
                        # Так как аккаунт найден, прерываем внутренний цикл
                    break 
            
            # Если во внутреннем цикле флаг сработал, выходим и из внешнего цикла тоже
        if account_found:
            break

    return account_found

def activate_2fa(account_id, session_id):
    sheet = client.open("SamoKassaUSERS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    search_value = str(account_id).strip()
    global account_found
    account_found = False

    for row_index, row in enumerate(all_rows, start=1):
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:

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
                        # Запрашиваем свежее значение из ячейки 2FA (колонка I)
                            fa2_value = str(sheet.cell(row_index, 9).value or "").strip()

                           # if fa2_value == "Подтвержден":
                                #break

                            time.sleep(2)

                        if fa2_value == "Подтвержден":
                            print("2FA успешно подтвержден.")

                            sheet.update_cell(row_index, 9, "Подтвержден")
                                
                            main.active_2fa_in_session = True

                            main.user_info()
                        else:
                            print("2FA не подтвержден.")
                            main.user_info()

                            break

                else:
                    print("2FA уже активен.")   

                    main.user_info() 

                break

        if account_found:
            break # Выходим из цикла строк

    return account_found

def de_activate_2fa(account_id):
    sheet = client.open("SamoKassaUSERS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    search_value = str(account_id).strip()
    global account_found
    account_found = False

    for row_index, row in enumerate(all_rows, start=1):
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:

                global active_2fa_in_session
                if main.active_2fa_in_session:
                    sheet.update_cell(row_index, 9, f"(Отключен)")

                    print("2FA успешно отключен.")

                    main.active_2fa_in_session = False

                    main.user_info()

                else:
                    print("2FA уже выключен.")    

                break

        if account_found:
            break # Выходим из цикла строк

def subcribe_activate(account_id, subscribe_id, status):
    main = sys.modules['__main__']

    try:
        sheet = client.open("SamoKassaPREMIUM").sheet1
        all_rows = sheet.get_all_values()

        search_value = str(account_id).strip()
        account_found = False

        # Ищем account_id по всей таблице
        for row in all_rows:
            # Проверяем, есть ли ID в какой-либо ячейке этой строки
            if any(cell.strip() == search_value for cell in row):
                account_found = True
                break

        # Добавляем запись о подписке
        sheet.append_row([account_id, subscribe_id, status])
        print(f"Подписка успешно подключена к аккаунту {account_id}!")

        return True

    except Exception as e:
        print(f"Ошибка при валидации подписки в Google Sheets: {e}")
        return False

def subcribe_de_activate(account_id):
    try:
        sheet = client.open("SamoKassaPREMIUM").sheet1
        all_rows = sheet.get_all_values()

        search_value = str(account_id).strip()

        # Ищем account_id по всей таблице
        for row_index, row in enumerate(all_rows, start=1):
            if any(cell.strip() == search_value for cell in row):

                sheet.delete_rows(row_index)
                print(f"Подписка 'SamoKassa PREMIUM' успешно отменена для {account_id}!")
                return True

        print(f"Аккаунт {account_id} не найден в базе!")
        return False

    except Exception as e:
        print(f"Ошибка при обновлении таблицы Google Sheets: {e}")
        return False

def subcribe_validation(account_id):
    sheet = client.open("SamoKassaPREMIUM").sheet1
    all_rows = sheet.get_all_values()

    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(account_id).strip()
    
    account_found = False # Флаг: нашли ли мы заказ вообще?

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                account_found = True # Отмечаем, что заказ аккаунт найден
                
                if col_index + 2 < len(row):
                    status_value = row[col_index + 2].strip()

                    if col_index + 1 < len(row):
                        global sub_id_value
                        sub_id_value = row[col_index + 1].strip()

                        if mono_api.subcribe_mono_validation(sub_id_value):

                            if status_value == "active": 
                                return True
                            else:
                                print("Подписка 'SamoKassa PREMIUM' не активна!")

                                print(f"[DEBUG] Статус подписки: {status_value}")
                                return False

                        else:
                            print("Подписка 'SamoKassa PREMIUM' не активна!")
                            print(f"[DEBUG] Статус подписки: {status_value}")    
                break 
            
            # Если во внутреннем цикле флаг сработал, выходим и из внешнего цикла тоже
        if account_found:
            break