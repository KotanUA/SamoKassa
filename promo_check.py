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

def promo_check(promo):
    sheet = client.open("SamoKassaPROMO").sheet1
    search_value = str(promo).strip()

    try:
        cell = sheet.find(search_value, in_column=1)

    except gspread.exceptions.CellNotFound:

        print(f"Промо-код {promo} не найден в базе!")
        return False

    row_index = cell.row
    row = sheet.row_values(row_index)

    promo_id_used_value = row[3].strip() if len(row) > 0 else ""
    discount_value = row[1].strip() if len(row) > 0 else ""

    if promo_id_used_value == "Нет":
        print(f"Промо-код {promo} найден в базе и не использован!")

        sheet.update_cell(row_index, 4, "Да")

        return True, discount_value

    elif promo_id_used_value == "Да":
        print(f"Промо-код {promo} найден в базе, но уже использован!")

        return False, discount_value

    else:
        print(f"Произошла ошибка валидации промо-кода {promo}! Повторите попытку.")   

        return False, discount_value