import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import random
from datetime import datetime

import os
from dotenv import load_dotenv

import barcode_generator

load_dotenv()

def cat_quote():
    quotes = [
        "Даже мы в шоке с таких цен",
        "Приятный бонус в виде скидки в действие",
        "Мы не можем это оплатить, извините",
        "Желаем вам отличного настроения!",
        "После таких цен можно месяц не есть"
    ]

    random_quote = random.choice(quotes)

    return random_quote

def accaunt_create_mail(target_mail, secret_code, user_name):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = os.getenv("SENDER_EMAIL")
    password = os.getenv("APP_PASSWORD")

    receiver_email = target_mail

    text = f"""Здравствуйте, {user_name}. Придоставляем Вам код для окончания регестрации Вашего аккаунта.
    Код для регестрации: {secret_code}
    Если у Вас появяться вопросы Вы всегда можете обратиться к нам, ответ на данное письмо.
    Надеемся Вам понравиться наша SamoKassa!"""  


    msg = MIMEText(text, "plain", "utf-8")
    msg["Subject"] = f"Код регестрации SamoKassa"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # Подключаемся к серверу и отправляем
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Включаем шифрование
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        print("Код успешно отправлен!")

    except Exception as error:
        print(f"Ошибка: {error}")

def password_reset_mail(target_mail, secret_code, user_name):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = os.getenv("SENDER_EMAIL")
    password = os.getenv("APP_PASSWORD")

    receiver_email = target_mail

    text = f"""Здравствуйте, {user_name}. Придоставляем Вам код для сброса пароля от аккаунта.
    Код для сброса: {secret_code}
    Если у Вас появяться вопросы Вы всегда можете обратиться к нам, ответ на данное письмо.
    Надеемся Вам понравиться наша SamoKassa!"""  


    msg = MIMEText(text, "plain", "utf-8")
    msg["Subject"] = f"Сброс пароля SamoKassa"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # Подключаемся к серверу и отправляем
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Включаем шифрование
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        print("Код успешно отправлен!")

    except Exception as error:
        print(f"Ошибка: {error}")        

def welcome_mail(target_mail, user_id, user_name, user_password):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = os.getenv("SENDER_EMAIL")
    password = os.getenv("APP_PASSWORD")
    receiver_email = target_mail

    # 1. Создаем мультипарт-контейнер
    msg = MIMEMultipart()
    msg["Subject"] = "Приветственное письмо SamoKassa"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    text = f"""Здравствуйте, {user_name}. Благодарим Вас за регистрацию в SamoKassa..."""  
    msg.attach(MIMEText(text, "plain", "utf-8"))

    # 2. Генерируем штрихкод и получаем путь к файлу
    barcode_file = barcode_generator.barcode_gen(user_id)

    # 3. Читаем файл с диска и добавляем в письмо
    with open(barcode_file, 'rb') as f:
        img_attachment = MIMEImage(f.read())
        img_attachment.add_header('Content-Disposition', 'attachment', filename=barcode_file)
        msg.attach(img_attachment)

    # 4. Отправка
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        print("Письмо успешно отправлено!")
        
        # (Опционально) Удаляем файл с диска после отправки, чтобы не копился мусор
        # os.remove(barcode_file)

    except Exception as error:
        print(f"Ошибка: {error}")


def send_mail(target_mail, sum_wo_pdv, sum_with_disc, discount, total_sum, basket, user_card, user_bank_code, mono_code, check_number):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = os.getenv("SENDER_EMAIL")
    password = os.getenv("APP_PASSWORD")

    receiver_email = target_mail

    basket_lines = []
    for i, item in enumerate(basket, 1):
        # Пересчитываем ПДВ для каждого товара, как в вашем консольном выводе
        price_no_pdv = item.product_price
        price_with_pdv = item.product_price * 1.2
        basket_lines.append(
            f"[{i}] {item.product_name} - {price_no_pdv} грн (Без ПДВ) - {price_with_pdv:.2f} грн (С ПДВ)"
        )

    # Объединяем все товары через перенос строки
    basket_text = "\n    ".join(basket_lines)

    # Создаем текст письма
    if user_bank_code == mono_code:
        text = f"""=== Электронный чек SamoKassa 0.1 №{check_number} ===.
        Список товаров: 
        {basket_text}
        ------------------------------------------------------------------
        Сумма без скидки и без ПДВ: {sum_wo_pdv} грн.
        Сумма со скидкой без ПДВ: {sum_with_disc} грн.
        Списано бонусов: {discount:.2f}
        Конечная сумма: {total_sum} грн
        Карта оплаты: {user_card}
        ------------------------------------------------------------------
        Дата и время: {datetime.now().replace(microsecond=0)}
        
        Цитата кота: {cat_quote()}"""

    else:
        text = f"""=== Электронный чек SamoKassa 0.1 №{check_number} ===.
        Список товаров: 
        {basket_text}
        ------------------------------------------------------------------
        Сумма без скидки и без ПДВ: {sum_wo_pdv} грн.
        Сумма со скидкой без ПДВ: {sum_with_disc} грн.
        Списано бонусов: {discount:.2f}%
        Конечная сумма: {total_sum} грн
        Карта оплаты: {user_card}
        ------------------------------------------------------------------
        Дата и время: {datetime.now().replace(microsecond=0)}"""  


    msg = MIMEText(text, "plain", "utf-8")
    msg["Subject"] = f"Электронный чек SamoKassa №{check_number}"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # Подключаемся к серверу и отправляем
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Включаем шифрование
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        print("Успешно отправлено!")

    except Exception as error:
        print(f"Ошибка: {error}")