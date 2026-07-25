import gspread
from oauth2client.service_account import ServiceAccountCredentials

import telegram
import string
import random

import asyncio
import time

scopes = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scopes)
client = gspread.authorize(creds)

def promo_gen():
    chars = string.ascii_letters + string.digits

    global promo_code
    digits_1 = "PROMO" #Первая часть
    digits_2 = ''.join(random.choices(string.digits, k=4)) #Вторая часть

    promo_code = digits_1 + "-" + digits_2

    global promo_discount
    promo_discount = random.randint(5, 15)

def send_promo():

    promo_gen()
    sheet = client.open("SamoKassaUSERS").sheet1
    
    tg_uids = sheet.col_values(7)
    
    uids_list = tg_uids[1:] if len(tg_uids) > 1 else []
    
    print(f"Всего пользователей с подключенным Телеграммом в базе: {len(uids_list)}")
    
    for index, uid in enumerate(uids_list, start=2): #start=2, т.к. 1-я строка - заголовок

        if uid != "0":
            print(f"[DEBUG] Строка {index}: TG UID = {uid}")
            telegram.send_push_notification(uid, f"Вы получили промо-код на скидку {promo_discount}%.\nПромо-код: `{promo_code}`")

            promo_save(promo_code, promo_discount, uid)

def promo_save(promo, discount, telegram_uid):
    sheet = client.open("SamoKassaPROMO").sheet1
    sheet.append_row([promo, discount, telegram_uid, "Нет"])

    print(f"[DEBUG] Промо-код {promo} успешно зарагестрирован!")
    

while True:
    send_promo()
    time.sleep(60)