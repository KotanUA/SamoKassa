import telebot
from telebot import types
from datetime import datetime
import random
import string

import os
from dotenv import load_dotenv

import mono_api
import barcode_generator

from supabase import create_client, Client

load_dotenv()

token = os.getenv("BOT_TOKEN") 

SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_API")

bot = telebot.TeleBot(token)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Глобальная корзина
tg_basket = []
total_price = 0

user_is_authorized = False
user_id_in_session = 0000
user_name_in_session = "Nullovich"

login_process = False

class product:
    def __init__(self, product_name, product_id, product_price):
        self.product_name = product_name
        self.product_id = product_id
        self.product_price = product_price

apple_fruit = product(product_name="Яблоко", product_id=0, product_price=30)
banana_fruit = product(product_name="Банан", product_id=1, product_price=40)
mango_fruit = product(product_name="Манго", product_id=2, product_price=50)
ananas_fruit = product(product_name="Ананас", product_id=3, product_price=60)
water_morshin = product(product_name="Вода 'Моршинская 1.5л'", product_id=4, product_price=35)
candies_roshen = product(product_name="Конфеты Roshen 'Киев вечерний'", product_id=5, product_price=150)
pizza_4_cheeses = product(product_name="Пицца '4 сыра'", product_id=6, product_price=350)
apple_juice_sadochok = product(product_name="Сок Садочок 'Яблочный'", product_id=7, product_price=75)

def display_basket(message):
    if len(tg_basket) >= 1:

        global total_price
        total_price = 0
        basket_text = "🛍️ **Список продуктов в корзине:**\n\n"

        for i, prod in enumerate(tg_basket, 1):
            basket_text += f"[{i}] {prod.product_name} - {prod.product_price} грн\n"
            total_price += prod.product_price * 1.2

        basket_text += f"\n💰 **Итого к оплате:** {total_price} грн"
        bot.send_message(message.chat.id, basket_text, parse_mode="Markdown")

    else:
        bot.send_message(message.chat.id, "У вас нет товаров в корзине")  

def user_account_login(account_id, message):
    msg = bot.send_message(message.chat.id, "Введите пароль от аккаунта:")

    response = (
        supabase.table("SamoKassaUSERS")
        .select("*")
        .eq("uid", account_id)
        .execute()
    )

    users = response.data

    if users:
        user = users[0]

        name_value = user.get("user_name")
        email_value = user.get("user_email")
        password_value = user.get("user_password")
              
        bot.register_next_step_handler(
            msg, 
            check_password, 
            account_id, 
            name_value, 
            email_value, 
            password_value
        )

        return True
                

    if not users:
        bot.send_message(message.chat.id, f"Аккаунт с ID {account_id} не найден.")
        return False


def user_account_2fa(account_id):
        
    response = (
        supabase.table("SamoKassaUSERS")
        .update({"2fa_status": "Подтвержден"})
        .eq("uid", account_id)
        .execute()
    )

    print(f"2FA успешно подтвержден для аккаунта ID: {account_id}")
    return True

    #else:
       # print("Ошибка при проверке 2FA!")
       # return False

@bot.callback_query_handler(func=lambda call: call.data.startswith('2fa_'))
def handle_2fa_click(call):
    # Разбираем callback: action, account_id, session_id
    data_parts = call.data.split('_')
    action = data_parts[1]
    account_id = int(data_parts[2])
    session_id = data_parts[3]

    if action == "approve":
        user_account_2fa(account_id)  # Теперь передаем правильный account_id!
        bot.answer_callback_query(call.id, "Вход подтвержден!")
        bot.edit_message_text(f"✅ Вход для сессии {session_id} успешно подтвержден!", call.message.chat.id, call.message.message_id)

    else:
        # Если отменили — ставим статус Отклонен
        supabase.table("SamoKassaUSERS").update({"2fa_status": "Отклонен"}).eq("uid", account_id).execute()
        bot.answer_callback_query(call.id, "Вход отклонен!")
        bot.edit_message_text("⛔ Попытка входа заблокирована.", call.message.chat.id, call.message.message_id) 

def check_password(message, account_id, name_value, email_value, password_value):
    global user_is_authorized, user_id_in_session, user_login_mail, user_name_in_session
    
    user_password_input = message.text.strip()

    response = (
        supabase.table("SamoKassaUSERS")
        .select("*")
        .eq("uid", account_id)
        .eq("user_password", user_password_input)
        .execute()
    )
    
    users = response.data

    if users:
        user = users[0]

        if int(user_password_input) == password_value:
            # Пароль верный — обновляем глобальные переменные
            user_is_authorized = True
            user_id_in_session = account_id
            user_login_mail = email_value
            user_name_in_session = name_value

            bot.send_message(
                message.chat.id, 
                f"Успешный вход!\n\nИмя: {name_value}\nПочта: {email_value}\nID: {account_id}"
            )

            start_message(message)
        else:
            # Пароль неверный — предлагаем ввести еще раз
            msg = bot.send_message(message.chat.id, "Неверный пароль! Попробуйте еще раз:")
            
            # Снова отправляем на проверку в эту же функцию
            bot.register_next_step_handler(
                msg, 
                check_password, 
                account_id, 
                name_value, 
                email_value, 
                password_value
            )

product_list = [
    apple_fruit, banana_fruit, mango_fruit, ananas_fruit, 
    water_morshin, candies_roshen, pizza_4_cheeses, apple_juice_sadochok
]


def save_to_sheet(basket, message, order_number, invoice_id):

    basket_str = ", ".join(str(p.product_id) for p in basket)
    try:
        user_id = message.from_user.id

        data = {
            "order_number": order_number,
            "products_list": basket_str,
            "telegram_uid": user_id,
            "uid": user_id_in_session,
            "mono_invoice_id": invoice_id,
            "total_price": total_price
            }
        
        response = supabase.table("SamoKassaORDERS").insert(data).execute()
    
    except Exception as e:
        print(f"Ошибка при записи: {e}")
        bot.send_message(message.chat.id, "❌ Не удалось сохранить данные в таблицу.")

@bot.message_handler(commands=['start'])
def start_message(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    buy_btn = types.KeyboardButton("🛒 Оформить заказ")
    barcode_btn = types.KeyboardButton("💈Штрихкод для авторизации")
    basket_btn = types.KeyboardButton("🛍️ Корзина")
    fruit_btn = types.KeyboardButton("🍉 Фрукты")
    potable_btn = types.KeyboardButton("⛲ Напитки")
    smachno_btn = types.KeyboardButton("🍕 Пиццы и конфеты")
    clear_btn = types.KeyboardButton("🧹 Очистить корзину")

    markup.add(fruit_btn, potable_btn, smachno_btn, buy_btn, barcode_btn, basket_btn, clear_btn)

    if user_is_authorized:
        bot.send_message(
            message.chat.id, 
            "🤖 Бот SamoKassa для оформления онлайн заказов.\n"
            "[0] Яблоко - 30грн\n[1] Банан - 40грн\n[2] Манго - 50грн\n[3] Ананас - 60грн\n"
            "[4] Вода 'Моршинская 1.5л' - 35грн\n[5] Конфеты Roshen 'Киев вечерний' - 150грн\n"
            "[6] Пицца '4 сыра' - 350грн\n[7] Сок Садочок 'Яблочный' - 75грн",
            reply_markup=markup 
        )

    elif not user_is_authorized:
        bot.send_message(
        message.chat.id, 
        "🤖 Бот SamoKassa для оформления онлайн заказов.\nВведите свой ID для авторизации.")    

def user_msg(user_id, text):
    bot.send_message(user_id, text)

@bot.message_handler(content_types=['text'])
def handle_text(message):
    
    if not user_is_authorized:
        user_account_login(message.text, message)

    if message.text == "Яблоко [ID 0]":
        tg_basket.append(product_list[0])
        bot.send_message(message.chat.id, "🍎 Яблоко добавлено в корзину!")
        
    elif message.text == "Банан [ID 1]":
        tg_basket.append(product_list[1])
        bot.send_message(message.chat.id, "🍌 Банан добавлен в корзину!")

    elif message.text == "Манго [ID 2]":
        tg_basket.append(product_list[2])
        bot.send_message(message.chat.id, "🥭 Манго добавлен в корзину!")

    elif message.text == "Ананас [ID 3]":
        tg_basket.append(product_list[3])  # <- ИСПРАВЛЕНО (было 3)
        bot.send_message(message.chat.id, "🍍 Ананас добавлен в корзину!")

    elif message.text == "Вода 'Моршинская 1.5л' [ID 4]":
        tg_basket.append(product_list[4])  # <- ИСПРАВЛЕНО (было 4)
        bot.send_message(message.chat.id, "⛲ Вода 'Моршинская 1.5л' добавлена в корзину!")

    elif message.text == "Конфеты Roshen 'Киев вечерний' [ID 5]":
        tg_basket.append(product_list[5])  # <- ИСПРАВЛЕНО (было 5)
        bot.send_message(message.chat.id, "🍫 Конфеты Roshen 'Киев вечерний' добавлены в корзину!")

    elif message.text == "Пицца '4 сыра' [ID 6]":
        tg_basket.append(product_list[6])  # <- ИСПРАВЛЕНО (было 6)
        bot.send_message(message.chat.id, "🍕 Пицца '4 сыра' добавлена в корзину!")

    elif message.text == "Сок Садочок 'Яблочный' [ID 7]":
        tg_basket.append(product_list[7])  # <- ИСПРАВЛЕНО (было 7)
        bot.send_message(message.chat.id, "🧃 Сок Садочок 'Яблочный' добавлен в корзину!")                                    

    elif message.text == "🍉 Фрукты":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        apple_btn = types.KeyboardButton("Яблоко [ID 0]")
        banana_btn = types.KeyboardButton("Банан [ID 1]")
        mango_btn = types.KeyboardButton("Манго [ID 2]")
        ananas_btn = types.KeyboardButton("Ананас [ID 3]")
        menu_btn = types.KeyboardButton("📒 Меню")

        markup.add(apple_btn, banana_btn, mango_btn, ananas_btn, menu_btn)
        bot.send_message(message.chat.id, "Меню выбора фруктов", reply_markup=markup)

    elif message.text == "⛲ Напитки":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        morshin_btn = types.KeyboardButton("Вода 'Моршинская 1.5л' [ID 4]")
        sadochok_apple_juice_btn = types.KeyboardButton("Сок Садочок 'Яблочный' [ID 7]")
        menu_btn = types.KeyboardButton("📒 Меню")

        markup.add(morshin_btn, sadochok_apple_juice_btn, menu_btn)
        bot.send_message(message.chat.id, "Меню выбора напитков", reply_markup=markup)

    elif message.text == "🍕 Пиццы и конфеты":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        roshen_candy_btn = types.KeyboardButton("Конфеты Roshen 'Киев вечерний' [ID 5]")
        pizza_4cheeses_btn = types.KeyboardButton("Пицца '4 сыра' [ID 6]")
        menu_btn = types.KeyboardButton("📒 Меню")

        markup.add(roshen_candy_btn, pizza_4cheeses_btn, menu_btn)
        bot.send_message(message.chat.id, "Меню выбора пицц и конфет", reply_markup=markup)

    elif message.text == "💈Штрихкод для авторизации":
        chars = string.digits
    
        user_barcode_password = ''.join(random.choices(chars, k=15))
        barcode_password_to_send = barcode_generator.barcode_gen(user_barcode_password)

        try:
            with open(barcode_password_to_send, 'rb') as photo_file:
                bot.send_photo(
                    chat_id=message.chat.id, 
                    photo=photo_file, 
                    caption="Ваш штрихкод для авторизации в SamoKassa"
                )

                response = (
                    supabase.table("SamoKassaUSERS")
                    .update({"user_barcode_password": user_barcode_password})
                    .eq("uid", user_id_in_session)
                    .execute()
                )

                os.remove(barcode_password_to_send)
        except FileNotFoundError:
            bot.reply_to(message, "Ошибка: Файл с штрихкодом не найден!")

    elif message.text == "📒 Меню":
        start_message(message)

    elif message.text == "🛍️ Корзина":

        display_basket(message)

    elif message.text == "🧹 Очистить корзину":
        tg_basket.clear()
        bot.send_message(message.chat.id, "Корзина успешно очищена.")  

    elif message.text == "🛒 Оформить заказ":
        if not tg_basket:
            bot.send_message(message.chat.id, "Ваша корзина пуста!")
            return
            
        try:

            display_basket(message)

            order_number = random.randint(1000, 9999)

            total_price_with_pdv = total_price

            payment_result = mono_api.mono_pay_hold(
                total_price_with_pdv, 
                order_number, 
                120, 
                message.from_user.id, 
                user_name_in_session
            )

            if payment_result.get("hold"):

                invoice_id = payment_result.get("invoice_id")
                save_to_sheet(tg_basket, message, order_number, invoice_id)
                
                # Красивый вывод состава заказа
                basket_items_names = ", ".join([p.product_name for p in tg_basket])
                
                bot.send_message(
                    message.chat.id, 
                    f"Заказ №{order_number} успешно оформлен на пользователя {user_name_in_session}(ID {user_id_in_session})!\nСостав: {basket_items_names}"
                )
                tg_basket.clear()

            else:
                bot.send_message(message.chat.id, "Не удалось провести платеж.")    
            
        except Exception as e:
            print(f"Ошибка записи: {e}")
            bot.send_message(message.chat.id, "Произошла ошибка при сохранении заказа.")

bot.infinity_polling()