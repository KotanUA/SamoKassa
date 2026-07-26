import gspread
from oauth2client.service_account import ServiceAccountCredentials
import sys

scopes = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scopes)
client = gspread.authorize(creds)

class event:
    def __init__(self, event_name, event_id, event_discount, event_status, event_req, screen_discount):
        self.event_name = event_name #Назваие ивента
        self.event_id = event_id #ID ивента
        self.event_discount = event_discount #Процент скидки
        self.event_status = event_status #Статус (активен или нет)     
        self.event_req = event_req #Требования для получения скидки
        self.screen_discount = screen_discount

sale_15 = event(event_name="Безумная распродажа", event_id=0, event_discount=0.85, screen_discount = 30, event_status=False, event_req=300)
sale_10 = event(event_name="Безумные выходные", event_id=1, event_discount=0.9, screen_discount = 10, event_status=False, event_req="sun")
fire_bonus = event(event_name="Горячие бонусы", event_id=2, event_discount=1.15, screen_discount = 15, event_status=False, event_req=250)

events_list = [sale_15, sale_10, fire_bonus]

def event_action(event_id, action):
    sheet = client.open("SamoKassaEVENTS").sheet1
    all_rows = sheet.get_all_values()

    main = sys.modules['__main__']

    # Приводим к строке и убираем пробелы, чтобы сравнение было точным
    search_value = str(event_id).strip()
    
    event_found = False # Флаг: нашли ли мы заказ вообще?

    # Перебираем строки
    for row_index, row in enumerate(all_rows, start=1):
        
        # Перебираем ячейки
        for col_index, cell_value in enumerate(row):
            
            if cell_value.strip() == search_value:
                event_found = True # Отмечаем, что заказ аккаунт найден
                
                # Проверяем колонку справа
                if col_index + 1 < len(row):
                    discount_value = row[col_index + 1].strip()

                    if col_index + 3 < len(row):
                        status_value = row[col_index + 3].strip()    

                        if discount_value and status_value: 
                            try:
                                
                                if action == "activate":
                                    global active_event

                                    sheet.update_cell(row_index, 4, "Активен")

                                    main.active_event = int(search_value)

                                if action == "deactivate":

                                    sheet.update_cell(row_index, 4, "Неактивен")

                                    main.active_event = 999

                                if action == "check":

                                    if status_value == "Активен":
                                        event_status = True

                                    elif status_value == "Неактивен":
                                        event_status = False

                                    else:
                                        event_status = False        

                            except ValueError:
                                print(f"❌ Ошибка: Не удалось распарсить ячейку. Содержимое: '{discount_value}'")
                    else:
                        print("❌ Ошибка: Соседняя ячейка справа пустая!")
                        
                        # Так как аккаунт найден, прерываем внутренний цикл
                    break 
            
            # Если во внутреннем цикле флаг сработал, выходим и из внешнего цикла тоже
        if event_found:
            break

    return event_status