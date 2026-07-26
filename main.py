import random
from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import string
import requests
import atexit
import re
import time

import emails
import change_info
import authorization
import discount
import events
import mono_api
import telegram
import test
import promo_check
import all_users_buys

import os
from dotenv import load_dotenv

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.prompt import Prompt, Confirm

load_dotenv()

console = Console()

scopes = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scopes)
client = gspread.authorize(creds)

user_is_authorized = False
user_id_in_session = 0000
user_mail_in_session = "testovich@gmail.com"
user_name_in_session = "Testovich"
user_password_in_session = 0000
user_discount_card_in_session = "0000-0000"
user_bonus_in_session = "0"
active_2fa_in_session = False

global user_subcribe_status_in_session
user_subcribe_status_in_session = False

user_telegram_uid_in_session = "0"

user_is_owner_of_order = False
order_is_get = False

password_need_to_reset = False

active_event = 999

invoice_value = "0"

global products_in_basket
products_in_basket = False

event_discount_sum = 0
status = ["Ожидает выдачи", "Выдан", "Отменен"]

def randome_quote_for_menu():
    quotes = [
        "Даже мы в шоке с таких цен",
        "Не теряйте бонусы! Оформите бонусную карту магазина!",
        "Экономьте деньги вместе с подпиский 'SamoKassa PREMIUM'",
        "Прогноз погоды на сегодня: денежный дождь с 7:00 до 23:59"
        "Желаем вам отличного настроения!",
        "Пакетик нужен?"
    ]

    if user_subcribe_status_in_session:
        quotes = [
        "Даже мы в шоке с таких цен",
        "Не теряйте бонусы! Оформите бонусную карту магазина!",
        "Прогноз погоды на сегодня: денежный дождь с 7:00 до 23:59",
        "Желаем вам отличного настроения!",
        "Пакетик нужен?"
    ]

    if user_discount_card_in_session != "0000-0000":
        quotes = [
        "Даже мы в шоке с таких цен",
        "Экономьте деньги вместе с подпиский 'SamoKassa PREMIUM'",
        "Прогноз погоды на сегодня: денежный дождь с 7:00 до 23:59",
        "Желаем вам отличного настроения!",
        "Пакетик нужен?"
    ]  

    if user_discount_card_in_session != "0000-0000" and user_subcribe_status_in_session:
        quotes = [
        "Даже мы в шоке с таких цен",
        "Прогноз погоды на сегодня: денежный дождь с 7:00 до 23:59",
        "Мы не можем это оплатить, извините",
        "Желаем вам отличного настроения!",
        "Режим 'Экономия PRO MAX' успешно активирован!",
        "Пакетик нужен?"
    ]      

    random_quote = random.choice(quotes)

    return random_quote

def generate_random_code(length=7):
    # Собираем наборы символов: буквы (A-Z, a-z) + цифры (0-9)
    chars = string.ascii_letters + string.digits
    
    # Случайным образом выбираем 7 символов и объединяем в одну строку
    return ''.join(random.choices(chars, k=length))

def online_order_check(order_number):
    sheet = client.open("SamoKassa").sheet1
    all_rows = sheet.get_all_values()

    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(order_number).strip()
    
    found_product_ids = [] 
    order_found = False

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                print(f"\n✅ Заказ №{order_number} найден в строке {row_index}!")
                order_found = True # Отмечаем, что заказ успешно найден
                
                # Проверяем колонку справа
                if col_index + 1 < len(row):
                    next_value = row[col_index + 1].strip()

                if col_index + 1 < len(row):
                    user_id_value = row[col_index + 4].strip()

                if col_index + 1 < len(row):
                    global status_value
                    status_value = row[col_index + 5].strip()

                if col_index + 6 < len(row):
                    global invoice_value
                    invoice_value = row[col_index + 6].strip()  

                if col_index + 7 < len(row):
                    global order_sum_value
                    order_sum_value = row[col_index + 7].strip()                  

                    if next_value and user_id_value and status_value: 
                        try:
                            if mono_api.finalize_hold(invoice_id=str(invoice_value), amount_uah=int(order_sum_value)):
                                if user_id_in_session == user_id_value and status_value != status[1]: 
                                    string_ids = next_value.split(',')
                                    product_ids = [int(x.strip()) for x in string_ids if x.strip().isdigit()]
                                    
                                    # Вывод инфо
                                    for product_id in product_ids:
                                        if (isinstance(product_list, dict) and product_id in product_list) or \
                                        (isinstance(product_list, list) and 0 <= product_id < len(product_list)):
                                            print(f"Товар: {product_list[product_id].product_name}, цена: {product_list[product_id].product_price} (ID: {product_id})")

                                    # Добавление в корзину
                                    for pid in product_ids:
                                        add_to_basket(pid, 1)

                                    global user_is_owner_of_order    
                                    user_is_owner_of_order = True

                                    sheet.update_cell(row_index, 6, status[1])

                                    global order_is_get   
                                    order_is_get = True

                                    found_product_ids.extend(product_ids)

                                else:
                                    print("Неизвестная ошибка связаная с финализацией оплаты через MonoBank API!")    
                            else:
                                print("Вы не являееться владельцем заказа либо он уже выдан.")
                                break

                        except ValueError:
                            print(f"❌ Ошибка: Не удалось распарсить ячейку. Содержимое: '{next_value}'")
                else:
                    print("❌ Ошибка: Соседняя ячейка справа пустая!")
                
                # Так как заказ найден, прерываем внутренний цикл
                break 
        
        # Если во внутреннем цикле флаг сработал, выходим и из внешнего цикла тоже
        if order_found:
            break

    if not order_found:
        print(f"Заказ {order_number} не найден во всей базе данных.")


    return found_product_ids, order_found

def user_name_check(user_name):
    sheet = client.open("SamoKassaUSERS").sheet1
    all_rows = sheet.get_all_values()

    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(user_name).strip()
    
    name_found = False #Найдено ли имя

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                name_found = True #Имя занято                      
                break 
            
            # Если во внутреннем цикле флаг сработал, выходим и из внешнего цикла тоже
        if name_found:
            break

    return name_found

def check_number_validation(input_check_number):
    sheet = client.open("SamoKassaCHECKS").sheet1
    all_rows = sheet.get_all_values()

    search_value = str(input_check_number).strip()
    
    # Перебираем строки
    for row in all_rows:
        # Перебираем ячейки
        for cell_value in row:
            if cell_value.strip() == search_value:
                return True # Номер чека найден (занят)
                
    return False # Номер чека свободен

def user_telegram_try_link(account_id, telegram_uid):
    sheet = client.open("SamoKassaUSERS").sheet1
    all_rows = sheet.get_all_values()

    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(account_id).strip()
    
    telegram_uid_has_linked = False #Привязан ли ТГ

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                
                if col_index + 5 < len(row):
                    telegram_uid_value = row[col_index + 5].strip()    

                    if not telegram_uid_value or telegram_uid_value == "0": 
                        try:

                            global user_telegram_uid_in_session

                            sheet.update_cell(row_index, 7, telegram_uid)

                            user_telegram_uid_in_session = telegram_uid

                            print(f"Telegram успешно привязан!")
                            telegram.send_push_notification(telegram_uid, f"{user_name_in_session}, благодорим Вас за привязку Telegram\nТеперь сюда будут приходить важные уведомления и новости SamoKassa.")

                            telegram_uid_has_linked = True

                            input("\nНажмите Enter, чтобы перейти в меню...")
                            user_info() 
          
                        except ValueError:
                            print(f"Ошибка: Не удалось распарсить ячейку. Содержимое: '{telegram_uid_value}'")

                    else:
                        print(f"К данному аккаунт уже привязан Telegram {telegram_uid_value}.")
                        user_info()        
                else:
                    print("❌ Ошибка: Соседняя ячейка справа пустая!")
                        
                break 
            
        if telegram_uid_has_linked:
            break

    return telegram_uid_has_linked

def send_2fa_request(telegram_uid: int, session_id: str):
    BOT_TOKEN = os.getenv("BOT_TOKEN") 
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": telegram_uid,
        "text": "*Попытка входа в Ваш аккаунт!*\nВы запрашивали доступ к SamoKassa?",
        "parse_mode": "Markdown",
        "reply_markup": {
            "inline_keyboard": [
                [
                    {
                        "text": "✅ Подтвердить", 
                        "callback_data": f"2fa_approve_{session_id}"
                    },
                    {
                        "text": "❌ Это не я!", 
                        "callback_data": f"2fa_deny_{session_id}"
                    }
                ]
            ]
        }
    }
    
    requests.post(url, json=payload)

def user_telegram_link(telegram_id):
    tg_code = generate_random_code(7)

    telegram.send_push_notification(telegram_id, f"Здравствуйте, {user_name_in_session}.\n Ваш код для привязки Telegram: `{tg_code}`")

    tg_code_input = Prompt.ask("[bold]Введите код для привязки [bold blue]Telegram[/bold blue] [/bold]")

    while True:
        if tg_code_input == tg_code:
            user_telegram_try_link(user_id_in_session, telegram_id)

        else:
            print("Неверный код!") 
            return   

def check_register(check_number, account_id, basket_products, total_sum, payment_card):
    sheet = client.open("SamoKassaCHECKS").sheet1

    try:
        date_now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

        basket_string = ", ".join(p.product_name for p in basket_products)

        sheet.append_row([check_number, account_id, basket_string, date_now, total_sum, payment_card])

    except Exception as e:
        print(f"Ошибка при записи: {e}")            

def user_info():

    content = Text()

    content.append(f"Ваше имя: {user_name_in_session}\n", style="bold")
    content.append(f"Ваш ID: {user_id_in_session}\n", style="bold")
    content.append(f"Ваша почта: {user_mail_in_session}\n", style="bold")
    content.append(f"Ваш пароль: {"*" * len(user_password_in_session)}\n", style="bold")

    content.append("─" * 36 + "\n", style="dim")

    if user_discount_card_in_session != "0000 0000":    
        content.append(f"Скидочная карта: {user_discount_card_in_session}\n", style="bold blue")
        content.append(f"Количество бонусов: {user_bonus_in_session}\n", style="bold blue")

    if user_telegram_uid_in_session != "0":
        content.append(f"Привязанный Telegram: {user_telegram_uid_in_session}\n", style="bold blue")  

    content.append("─" * 36 + "\n", style="dim\n")

    if active_2fa_in_session == True:
        content.append("2FA: включен\n", style="bold green")

    if active_2fa_in_session == False:
        content.append("2FA: выключен\n", style="bold red")   

    global user_subcribe_status_in_session
    if user_subcribe_status_in_session == True:
        content.append("Подписка 'SamoKassa PREMIUM' активна\n", style="bold yellow")

    if user_subcribe_status_in_session == False:
        content.append("Подписка 'SamoKassa PREMIUM' не активна\n", style="bold gray")                 

    content.append("─" * 36 + "\n", style="dim\n")

    content.append("[1] Изменить информация\n", style="bold")
    content.append("[2] Меню\n", style="bold")

    console.print(Panel(content, title=f"Информация про аккаунт {user_name_in_session}(ID: {user_id_in_session})"))    

    info_choise = Prompt.ask("[bold]Введите номер действия [/bold]", choices=["1", "2"])

    info_choice = Text()

    if info_choise == "1":
        info_choice.append("[1] Изменить пароль\n", style="bold")
        info_choice.append("[2] Изменить имя\n", style="bold")
        info_choice.append("[3] Изменить почту\n", style="bold")

        info_choice.append("─" * 36 + "\n", style="dim\n")

        info_choice.append("[4] Зарегистрировать скидочную карту\n", style="bold blue")
        info_choice.append("[5] Привязать Telegram\n", style="bold blue")

        info_choice.append("─" * 36 + "\n", style="dim\n")

        info_choice.append("[6] Подключить Подписку 'SamoKassa PREMIUM'\n", style="bold yellow")
        info_choice.append("[7] Отключить Подписку 'SamoKassa PREMIUM'\n", style="bold gray")

        info_choice.append("─" * 36 + "\n", style="dim\n")

        info_choice.append("[8] Включить 2FA\n", style="bold green")
        info_choice.append("[9] Отключить 2FA\n", style="bold red")

        info_choice.append("─" * 36 + "\n", style="dim\n")

        info_choice.append("[10] Назад\n", style="bold")

        console.print(Panel(info_choice, title=f"Редактирование аккаунта"))

        change_info_choice = Prompt.ask("[bold]Введите [bold blue]номер изменения[/bold blue][/bold]", choices=['1', '2', '3', '4', '5', '6', '7', '8', '9', '10'])

        if change_info_choice == "1":
            new_password = int(Prompt.ask("[bold]Введите [bold blue]новый пароль[/bold blue] [/bold]"))
            change_info.user_password_change(user_id_in_session, new_password)

        if change_info_choice == "2":
            new_name = Prompt.ask("[bold]Введите [bold blue]новое имя[/bold blue] [/bold]")
            change_info.user_name_change(user_id_in_session, new_name) 

        if change_info_choice == "3":
            pass

        if change_info_choice == "4":
            discount.user_discount_create(user_id_in_session)

        if change_info_choice == "5":
            user_telegram_uid = Prompt.ask("[bold]Введите ваш [bold blue]Telegram UID[/bold blue] [/bold]")
            user_telegram_link(user_telegram_uid)

        if change_info_choice == "6":

            if user_subcribe_status_in_session == False:

                if mono_api.subcribe_mono_pay(user_id_in_session):

                    user_subcribe_status_in_session = True

            else:
                print("Подписка 'SamoKassa PREMIUM' уже активна!")        

        if change_info_choice == "7":

            if change_info.subcribe_validation(user_id_in_session):
                if mono_api.subcribe_mono_cancel(change_info.sub_id_value, user_id_in_session):

                    user_subcribe_status_in_session = False

                else:
                    print("Подписка 'SamoKassa PREMIUM' не была активна (1)!")  

            else:
                print("Подписка 'SamoKassa PREMIUM' не была активна (2)!")              

        if change_info_choice == "8":
            change_info.activate_2fa(user_id_in_session, authorization.session_id)

        if change_info_choice == "9":
            change_info.de_activate_2fa(user_id_in_session)    

        if change_info_choice == "10":
            user_info()      

    elif info_choise == "2":
        menu()    

class product:
    def __init__(self, product_name, product_id, product_price, bonus_value):
        self.product_name = product_name #Назваие продукта
        self.product_id = product_id #ID продукта
        self.product_price = product_price #Цена продукта
        self.bonus_value = bonus_value #Кол-во бонусов 

apple_fruit = product(product_name="Яблоко", product_id=0, product_price=30, bonus_value=2) #Яблоко
banana_fruit = product(product_name="Банан", product_id=1, product_price=40, bonus_value=3) #Банан
mango_fruit = product(product_name="Манго", product_id=2, product_price=50, bonus_value=4) #Манго
ananas_fruit = product(product_name="Ананас", product_id=3, product_price=60, bonus_value=5) #Ананас
water_morshin = product(product_name="Вода 'Моршинская 1.5л'", product_id=4, product_price=35, bonus_value=3) #Вода "Моршинская"
candies_roshen = product(product_name="Конфеты Roshen 'Киев вечерний'", product_id=5, product_price=150, bonus_value=10) #Конфеты Рошен
pizza_4_cheeses = product(product_name="Пицца '4 сыра'", product_id=6, product_price=350, bonus_value=30) #Пицца 4 сыра
apple_juice_sadochok = product(product_name="Сок Садочок 'Яблочный'", product_id=7, product_price=75, bonus_value=8) #Сок Садочек "Яблочный"

product_list = [apple_fruit, banana_fruit, mango_fruit, ananas_fruit, water_morshin, candies_roshen, pizza_4_cheeses, apple_juice_sadochok]

basket = []

def product_choice():
    i = 0
    
    content = Text()

    while i < len(product_list):
        content.append(f"ID: ", style="bold")
        content.append(f"{product_list[i].product_id}", style="bold blue")
        content.append(" | ", style="dim")
        content.append("Название: ", style="bold")
        content.append(f"{product_list[i].product_name}", style="bold yellow")
        content.append(" | ", style="dim")
        content.append("Цена: ", style="bold")
        content.append(f"{product_list[i].product_price}грн\n", style="bold green")

        i += 1

    console.print(Panel(content, title=f"Список товаров SamoKassa"))

def add_to_basket(product_id=4308, product_count = 0):
    idx = int(product_id)
    i = int(product_count)

    while i != 0:
        basket.append(product_list[idx]) 
        i -= 1

    print(f"--- Товар '{product_list[idx].product_name}' в количестве {product_count} штук успешно добавлен в корзину! ---")

    return True

def basket_list():

    i = 0
    num_of_basket = 1
    global product_sum
    product_sum = 0

    global bonus_sum
    bonus_sum = 0

    while i < len(basket):

        product_sum += basket[i].product_price
        bonus_sum += basket[i].bonus_value

        i += 1
        num_of_basket += 1 
    
def total_check(total_sum):

    while True:
        global check_number
        check_number = random.randint(100, 9999)

        if check_number_validation(check_number): #Если номер уже есть
            print(f"[DEBUG] Чек №{check_number} уже существует. Повторная генерация номера...")
        else:
            break  

    i = 0
    num_of_list = 1
    formatted_sum = f"{total_sum:.2f}"

    global invoice_value

    now = datetime.now()

    user_buys = float(user_bonus_in_session.replace(',', '.'))
    global discount_card_discount
    discount_card_discount = min(float(user_bonus_in_session), total_sum)

    global discount_card_remove
    discount_card_remove = float(user_bonus_in_session) - discount_card_discount

    if active_event != 999 and active_event not in [2]:
        global event_discount_sum
        event_discount_sum = total_sum * events.events_list[active_event].event_discount

    # 5. Процент скидки (с защитой от деления на 0)
    if total_sum > 0:
        discount_percent = ((total_sum - event_discount_sum) / total_sum) * 100
    else:
        discount_percent = 0.0


    def bonus_action_in_check():
        if discount.discount_card_validation(user_id_in_session):

            global total_bonus
            total_bonus = round(discount_card_remove + bonus_sum, 0)

            if active_event in [2] and total_sum >= events.events_list[active_event].event_req:
                total_bonus = round(discount_card_remove + bonus_sum * events.events_list[active_event].event_discount, 0)

            if user_subcribe_status_in_session:
                total_bonus = round(discount_card_remove + bonus_sum * 1.2, 0) 

                if active_event in [2] and total_sum >= events.events_list[active_event].event_req:
                    total_bonus = round(discount_card_remove + bonus_sum * 2.35, 0)

            discount.discountcard_bonus_action("add", user_id_in_session, total_bonus)

            global user_bonus_in_session
            user_bonus_in_session = total_bonus

        else:
            print("DEBUG: Валидация не пройдена, операция отменена.")

    def total_sums(basket_sum, event_discount_sum_for_check, total_bonus_for_check, bonus_sum_for_check):

        global payment_status
        payment_status = False 

        used_promo_choice = Confirm.ask("[bold]Использовать [bold yellow]промо-код[/bold yellow]? [/bold]")

        if used_promo_choice:
            user_promo_input = Prompt.ask("[bold]Введите [bold yellow]промо-код[/bold yellow] [/bold]")

            global promo_status

            promo_status = False

            promo_status, checked_promo = promo_check.promo_check(user_promo_input)
            
            if promo_status:
                global promo_discount
                promo_discount = checked_promo

            else:
                promo_status = False

        elif not used_promo_choice:
            promo_status = False

        else:
            pass        

        content = Text()
        
        content.append("Ожидаем оплаты.\n", style="bold yellow")

        content.append("Список товаров:\n", style="bold cyan")
            
        for i, item in enumerate(basket, 1):
            price_no_vat = item.product_price
            price_vat = item.product_price * 1.2

            content.append(f"[{i}] {item.product_name}\n")
            content.append(f"{price_no_vat:.2f} грн (Без ПДВ) | {price_vat:.2f} грн (С ПДВ)\n", style="dim")

        content.append("─" * 36 + "\n", style="dim")

        content.append(f"Сумма без скидки: {basket_sum:.2f} грн\n", style="bold")

        medium_sum = basket_sum

        if active_event != 999 and active_event not in [2]:
            content.append(f"Сумму со скидкой без ПДВ: {event_discount_sum_for_check:.2f} грн\n", style="bold")
            content.append(f"Скидка: {events.events_list[active_event].screen_discount:.2f}%\n", style="bold green")
            medium_sum = event_discount_sum_for_check
            content.append(f"Сумма со скидкой и ПДВ: {medium_sum * 1.2:.2f} грн\n", style="bold")
            content.append(f"ПДВ (20%): {medium_sum * 0.2:.2f} грн\n", style="bold red")

        else:
            content.append(f"Сумма с ПДВ: {medium_sum * 1.2:.2f} грн\n", style="bold")
            content.append(f"ПДВ (20%): {medium_sum * 0.2:.2f} грн\n", style="bold red")
        if user_discount_card_in_session != "0000 0000":

            if total_bonus_for_check > medium_sum:
                total_bonus_for_check = medium_sum

            if total_bonus_for_check < 0:
                total_bonus_for_check = 0    

            content.append("─" * 36 + "\n", style="dim")

            content.append(f"Списано бонусов: {int(total_bonus_for_check)}\n", style="bold blue")

            if user_subcribe_status_in_session:

                if active_event in [2] and basket_sum >= events.events_list[active_event].event_req:
                    content.append(f"Начислено бонусов (+{events.events_list[active_event].screen_discount + 20}%): {int(bonus_sum_for_check * 2.35)}\n", style="bold yellow")
                subcribe_discount = random.randint(5, 15)
                
                content.append(f"Скидка по подписке: {subcribe_discount:.0f}%\n", style="bold yellow")
                total_sum = medium_sum * (1 - subcribe_discount / 100) - total_bonus_for_check

            if active_event in [2] and basket_sum >= events.events_list[active_event].event_req and not user_subcribe_status_in_session:
                content.append(f"Начислено бонусов (+{events.events_list[active_event].screen_discount}%): {int(bonus_sum_for_check * events.events_list[active_event].event_discount)}\n", style="bold yellow")

            else:
                content.append(f"Начислено бонусов: {int(bonus_sum_for_check)}\n", style="bold yellow")    
            
                total_sum = medium_sum - total_bonus_for_check

            if promo_status:
                content.append(f"Скидка по промо-коду: {int(promo_discount):.0f}%\n", style="bold green")
                total_sum = total_sum * (1 - int(promo_discount) / 100) 

            if total_sum <= 0:
               total_sum = 1

            content.append("─" * 36 + "\n", style="dim")

            content.append(f"Итоговая сумма: {total_sum * 1.2:.2f} грн\n", style="bold blue")
        else:
            total_sum = medium_sum

            content.append(f"Итоговая сумма: {total_sum * 1.2:.2f} грн\n", style="bold blue") 

        console.print(Panel(content, title=f"Чек №{check_number} SamoKassa"))    

        input("Нажмите Enter чтобы перейти к оплате...")
        mono_result = mono_api.mono_pay(float(total_sum * 1.2), check_number)
        if invoice_value == "0":
            if mono_result:
                global user_bank_name

                user_bank_name = mono_result["paymentInfo"]["paymentSystem"]
                user_payment_card = mono_result["paymentInfo"]["maskedPan"]

                payment_status = True

                check_register(check_number, user_id_in_session, basket, total_sum * 1.2, user_payment_card)
             
            else:
                print("Ошибка оплаты.") 

        if payment_status == True:
            email_send_choice = Confirm.ask("Отправить чек на электронную почту? ")

            if email_send_choice:
                user_email = user_mail_in_session

                emails.send_mail(user_email, basket_sum, total_sum, float(user_bonus_in_session), total_sum * 1.2, basket, user_payment_card, user_bank_name, "visa", check_number)

            else:
                pass         
                    

    total_sums(total_sum, event_discount_sum, float(user_bonus_in_session) , bonus_sum)

    if payment_status == False:
        basket.clear()
        menu()
    
    print("-------------------------")  
    print(datetime.now().replace(microsecond=0)) 

    if user_bank_name == "visa":
        print(f"Цитата кота: {emails.cat_quote()}")

        input("\nНажмите Enter, чтобы перейти в меню...")

    basket.clear()
    bonus_action_in_check()

    menu()  

def menu():
    global user_is_authorized

    i = 0
    while i < len(events.events_list):
        if events.event_action(i, "check"):

            global active_event
            active_event = i

            break

        i += 1

    while True:

        if not user_is_authorized:
            login_choice = Confirm.ask("[bold yellow]Вы уже зарегистрированы? [/bold yellow]")

            if not login_choice:
                account_name = Prompt.ask("[bold]Введите желаемое [bold blue]имя[/bold blue] [/bold]")
                account_email = Prompt.ask("[bold]Введите [bold blue]почту[/bold blue] [/bold]")
                account_password = Prompt.ask("[bold]Введите [bold blue]пароль[/bold blue] [/bold]")

                if not user_name_check(account_name):
                    authorization.user_account_create(account_name, account_email, account_password)
                    # Успешно создали -> идём на следующую итерацию главного цикла
                    continue
                else:
                    print("Имя занято! Введите другое имя.")  
                    continue  # Повторяем шаг без рекурсии

            elif login_choice:
                user_input_id = Prompt.ask("[bold]Введите [bold blue]ID[/bold blue] аккаунта для авторизации [/bold]")

                if authorization.user_account_login(user_input_id):
                    pass
                else:
                    print(f"Аккаунт {user_input_id} не найден в базе!")
                    continue  # Пробуем снова

            else:
                print("Неверный выбор!")
                continue

        #Меню

        left_menu = Text()

        left_menu.append(f"{user_name_in_session}, рады видеть Вас!\n", style="bold cyan")

        left_menu.append("─" * 36 + "\n", style="dim\n")

        left_menu.append("[1] Перейти к покупке товаров\n", style="bold")
        left_menu.append("[2] Пробить онлайн заказ\n", style="bold")
        left_menu.append("[3] Информация про аккаунт\n", style="bold")

        left_menu.append("─" * 36 + "\n", style="dim\n")

        left_menu.append("[4] Сменить аккаунт\n", style="yellow bold")
        left_menu.append("[5] Выйти из программы\n", style="red bold")

        right_info = Text()

        if active_event != 999:
            
            right_info.append("Акция дня:\n", style="bold cyan")
            right_info.append("─" * 10 + "\n", style="dim")

            right_info.append("Название: ", style="bold")
            right_info.append(f"{events.events_list[active_event].event_name}\n", style="bold blue")
            right_info.append("Условие акции: покупка больше чем на ", style="bold")
            right_info.append(f"{events.events_list[active_event].event_req} грн\n", style="bold green")

            if events.events_list[active_event].event_discount > 0.9:
                right_info.append("Дополнительные бонусы: ", style="bold")
                right_info.append(f"{events.events_list[active_event].screen_discount}%\n", style="bold yellow")

            else:
                right_info.append("Скидка: ", style="bold")
                right_info.append(f"{events.events_list[active_event].screen_discount}%\n", style="bold yellow")

        else:

            quote = randome_quote_for_menu()
            all_user_buys_for_menu = all_users_buys.check_all_buys(user_id_in_session)

            right_info.append("Ваш профиль: \n", style="bold cyan")
            right_info.append("─" * 10 + "\n", style="dim")

            right_info.append("Статус PREMIUM: ", style="bold")

            if user_subcribe_status_in_session:
                right_info.append("Активен \n", style="bold yellow")

            else:
                right_info.append("Не активен \n", style="bold dim")

            right_info.append("Бонусная карта: ", style="bold")
            right_info.append(f"{user_discount_card_in_session}\n", style="bold green")
            right_info.append("Количество бонусов: ", style="bold")
            right_info.append(f"{user_bonus_in_session}\n", style="bold blue")
            right_info.append("Количество покупок: ", style="bold")
            right_info.append(f"{all_user_buys_for_menu}\n", style="bold blue") 

            right_info.append("─" * 20 + "\n", style="dim") 
            right_info.append(f"{quote}\n", style="bold green")

        grid = Table.grid(expand=True)
        grid.add_column()
        grid.add_column(justify="right")

        grid.add_row(left_menu, right_info)

        # 4. Выводим всё в одной Панели
        console.print(Panel(grid, title="SamoKassa 0.1 MENU"))

        action_user_choice = Prompt.ask("[bold]Выберете действие [/bold]", choices=["1", "2", "3", "4", "5"])

        if action_user_choice == "1":
            product_choice()

            # Внутренний цикл добавления товаров
            while True:
                user_input = Prompt.ask("[bold]Введите [bold blue]номер товаров[/bold blue] и [bold yellow]жилаемо кол-во[/bold yellow] через запятую ([bold red]Для выхода - 'выход'[/bold red]) [/bold]").strip().lower()

                if user_input == "выход":
                    break 

                elif user_input != "":    
                    try:
                        product_id, product_count = [int(x.strip()) for x in user_input.split(",")]
                        if add_to_basket(product_id, product_count):

                            global products_in_basket
                            products_in_basket = True

                        else:
                            products_in_basket = False
                        
                    except ValueError:
                        print("Ошибка: введите два числа через запятую (например: 0, 2)!")
                        continue

                    more = Confirm.ask("[bold]Добавить еще товар?[/bold]")
                    if not more:
                        break       

                else:
                    print("Вы ничего не ввели!")

            if products_in_basket:
                basket_list()  

                total_check(total_sum=product_sum)

            else:
                pass   
                      

        if action_user_choice == "2":
            order_number = Prompt.ask("[bold]Введите [bold blue]номер заказа [/bold blue] [/bold]")

            # 1. Распаковываем кортеж в ДВЕ переменные
            current_order_ids, order_found = online_order_check(order_number)   

            # 2. Проверяем флаг: если заказ НЕ найден, сразу останавливаем процесс
            if not order_found:
                print("Действие отменено, так как заказ не был найден.")
                
            # 3. А если найден — спокойно работаем с корзиной и оплатой
            elif user_is_owner_of_order:
                basket_list()  
                total_check(total_sum=product_sum)

            elif not user_is_owner_of_order or order_is_get:
                menu()

        if action_user_choice == "3":
            user_info()            

        if action_user_choice == "4":
            user_is_authorized = False
            authorization.user_account_unlogin(user_id_in_session)

            print("Вы вышли из аккаунта.")
            continue  # Возвращает в начало к авторизации

        if action_user_choice == "5":
            print("Завершение работы...")

            exit()

atexit.register(authorization.user_account_unlogin, user_id_in_session)

if __name__ == "__main__":
    menu()          
