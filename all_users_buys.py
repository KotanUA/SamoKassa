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

def check_all_buys(account_id):
    sheet = client.open("SamoKassaCHECKS").sheet1
    all_rows = sheet.get_all_values()

    search_value = str(account_id).strip()
    
    # 1. Объявляем счётчик ДО всех циклов
    buys_value = 0

    # Перебираем строки и ячейки
    for row in all_rows:
        for cell_value in row:
            if str(cell_value).strip() == search_value:
                buys_value += 1
    
    # 3. Возвращаем результат ПОСЛЕ завершения всех циклов
    return buys_value        