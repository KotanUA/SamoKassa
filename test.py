import gspread
from oauth2client.service_account import ServiceAccountCredentials

scopes = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scopes)
client = gspread.authorize(creds)

def test():
    sheet = client.open("SamoKassaUSERS").sheet1
    
    # Получаем список всех значений из 3-й колонки
    tg_uids = sheet.col_values(7)
    
    # Если есть заголовки (первая строка — "TG UID"), убираем их через tg_uids[1:]
    uids_list = tg_uids[1:] if len(tg_uids) > 1 else []
    
    print(f"Всего пользователей с подключенным Телеграммом в базе: {len(uids_list)}")
    
    for index, uid in enumerate(uids_list, start=2): # start=2, т.к. 1-я строка — заголовок

        if uid != "0":
            print(f"Строка {index}: TG UID = {uid}")
        