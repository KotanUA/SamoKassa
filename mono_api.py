import requests
import time
import os
from dotenv import load_dotenv
import qrcode
from qrcode.main import QRCode
import io

from rich.console import Console
from rich.panel import Panel

import telegram
import change_info

load_dotenv()

console = Console()

MONO_TOKEN = os.getenv("MONO_API")

card_token = 0

def render_nano_qr(qr):
    matrix = qr.get_matrix()
    lines = []
    
    # Шаг в 2 строки по вертикали
    for y in range(0, len(matrix), 2):
        row = ""
        for x in range(len(matrix[0])):
            top = matrix[y][x]
            bottom = matrix[y + 1][x] if y + 1 < len(matrix) else False

            if top and bottom:
                row += "█"
            elif top and not bottom:
                row += "▀"
            elif not top and bottom:
                row += "▄"
            else:
                row += " "
        lines.append(row)
        
    return "\n".join(lines)

def show_qr_in_panel(pay_url):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=1,
        border=0,  # Нулевой border!
    )
    qr.add_data(pay_url)
    qr.make(fit=True)

    qr_str = render_nano_qr(qr)

    # Panel с минимальным padding (padding=(0, 1) уберет пустые строки сверху и снизу)
    console.print(
        Panel(
            qr_str,
            title="[bold]QR[/bold]",
            expand=False,
            padding=(0, 1),
            style="bright_white"
        )
    )
def mono_pay(amount_uah: float, order_id: str, timeout_seconds: int = 120):
    headers = {
        "X-Token": MONO_TOKEN,
        "Content-Type": "application/json"
    }
    
    create_url = "https://api.monobank.ua/api/merchant/invoice/create"
    payload = {
        "amount": int(round(float(amount_uah) * 100)),  # Копейки
        "ccy": 980,
        "merchantPaymInfo": {
            "destination": f"Оплата замовлення #{order_id} в SamoKassa",
            "comment": f"Замовлення #{order_id}"
        }
    }

    res = requests.post(create_url, json=payload, headers=headers).json()

    invoice_id = res.get("invoiceId")
    pay_url = res.get("pageUrl")

    if not invoice_id:
        print("❌ Ошибка при создании счета:", res)
        return False

    show_qr_in_panel(pay_url)

    with console.status("Ожидаем оплаты...", spinner="dots"):
        status_url = f"https://api.monobank.ua/api/merchant/invoice/status?invoiceId={invoice_id}"
    
        start_time = time.time()
        
        while time.time() - start_time < timeout_seconds:
            # Запрашиваем статус
            status_res = requests.get(status_url, headers=headers).json()
            current_status = status_res.get("status")
            fail_reason = status_res.get("failureReason")

            if current_status == "success":
                print("\nОплата прошла успешно!")
                print(f"Статус оплаты ---> {current_status} <---")

                payment_info_data = status_res.get("paymentInfo") or {}
                # Возвращаем полный ответ
                return {
                    "success": True,
                    "paymentInfo": {
                        "maskedPan": payment_info_data.get("maskedPan"),
                        "paymentSystem": payment_info_data.get("paymentSystem")
                    }
                }

            elif current_status in ["failure", "expired"]:
                print(f"Оплата не удалась! Причина: {fail_reason}")
                return False

        # Ждем 3 секунды перед следующей проверкой
        print(".", end="", flush=True)
        time.sleep(3)

    print("\nВремя ожидания оплаты истекло.")
    return {"success": False, "status": "timeout"}

def subcribe_mono_pay(user_id: str, timeout_seconds: int = 120):
    headers = {
        "X-Token": MONO_TOKEN,
        "Content-Type": "application/json"
    }
    
    create_url = "https://api.monobank.ua/api/merchant/subscription/create"
    payload = {
        "amount": 10000,  # 100 грн в копейках
        "ccy": 980,
        "merchantPaymInfo": {
            "destination": "SamoKassa PREMIUM",
            "comment": "Оплата підписки 'SamoKassa PREMIUM'"
        },
        "interval": "1d"
    }

    res = requests.post(create_url, json=payload, headers=headers).json()

    subscriptionId = res.get("subscriptionId")
    pay_url = res.get("pageUrl")

    if not subscriptionId:
        print("Ошибка при создании счета:", res)
        return False

    show_qr_in_panel(pay_url)

    with console.status("Ожидаем оплаты...", spinner="dots"):
        status_url = f"https://api.monobank.ua/api/merchant/subscription/status?subscriptionId={subscriptionId}"
    
        start_time = time.time()
        
        while time.time() - start_time < timeout_seconds:
            status_res = requests.get(status_url, headers=headers).json()
            current_status = status_res.get("status")
            fail_reason = status_res.get("failureReason")

            # 1. Успешная оплата
            if current_status == "active":
                print("\nПодписка успешно подключена!")

                sub_id = status_res.get("subscriptionId")
                if change_info.subcribe_activate(user_id, sub_id, current_status):

                    return True

                else:
                    print("Ошибка оформления подписки! Повторите попытку.") 

            # 2. Ошибка или отмена платежа
            elif current_status in ["failed", "expired", "canceled"]:
                print(f"\nОплата не удалась! Статус: {current_status}. Причина: {fail_reason}")
                return False
            
            time.sleep(2)  # Пауза 2 секунды между проверками

        print("\n Время ожидания оплаты истекло.")
        return {"success": False, "status": "timeout"}

def subcribe_mono_validation(sub_id: str, timeout_seconds: int = 120):
    headers = {
        "X-Token": MONO_TOKEN,
        "Content-Type": "application/json"
    }
    
    create_url = "https://api.monobank.ua/api/merchant/subscription/status"
    payload = {
        "subscriptionId": sub_id
    }

    res = requests.post(create_url, json=payload, headers=headers).json()

    status_url = f"https://api.monobank.ua/api/merchant/subscription/status?subscriptionId={sub_id}"
    
    status_res = requests.get(status_url, headers=headers).json()
    current_status = status_res.get("status")
    fail_reason = status_res.get("failureReason")

    if current_status == "active":
        return True

    elif current_status in ["failed", "expired", "canceled"]:
        print(f"\nОшибка валидации подписки! Статус: {current_status}. Причина: {fail_reason}")
        return False

    else:
        print(f"\nОшибка валидации подписки! Статус: {current_status}. Причина: {fail_reason}")

def subcribe_mono_cancel(sub_id: str, user_id, timeout_seconds: int = 120):
    headers = {
        "X-Token": MONO_TOKEN,
        "Content-Type": "application/json"
    }
    
    create_url = "https://api.monobank.ua/api/merchant/subscription/edit"
    payload = {
        "subscriptionId": sub_id,
        "action": "cancel"
    }

    res = requests.post(create_url, json=payload, headers=headers).json()

    status_url = f"https://api.monobank.ua/api/merchant/subscription/status?subscriptionId={sub_id}"
    
    
    status_res = requests.get(status_url, headers=headers).json()
    current_status = status_res.get("status")
    fail_reason = status_res.get("failureReason")

    if current_status == "cancelled":
        change_info.subcribe_de_activate(user_id)

        return True


    elif current_status in ["failed", "expired", "activate"]:
        print(f"\nОшибка отмены подписки! Статус: {current_status}. Причина: {fail_reason}")
        return False

    else:
        print(f"\nОшибка отмены подписки! Статус: {current_status}. Причина: {fail_reason}")    


def mono_pay_hold(amount_uah: float, order_id: str, timeout_seconds: int = 120, telegram_id=0, user_name="Testovich"):
    headers = {
        "X-Token": MONO_TOKEN,
        "Content-Type": "application/json"
    }
    
    create_url = "https://api.monobank.ua/api/merchant/invoice/create"
    payload = {
        "amount": int(round(float(amount_uah) * 100)),  # Копейки
        "ccy": 980,
        "merchantPaymInfo": {
            "destination": f"Оплата онлайн замовлення #{order_id} в SamoKassaBOT",
            "comment": f"Онлайн замовлення #{order_id}",
        },
        "paymentType": "hold"
    }

    print("Создаем счет в Monobank...")
    res = requests.post(create_url, json=payload, headers=headers).json()

    invoice_id_hold = res.get("invoiceId")
    pay_url = res.get("pageUrl")

    status_url = f"https://api.monobank.ua/api/merchant/invoice/status?invoiceId={invoice_id_hold}"

    status_res = requests.get(status_url, headers=headers).json()
    fail_reason = status_res.get("failureReason")

    if not invoice_id_hold:
        print("❌ Ошибка при создании счета:", res)
        return False

    print("\n" + "="*40)
    print(f"Ссылка для оплаты отправлена пользователю {telegram_id}!")

    telegram.send_push_notification(telegram_id, f"Здравствуйте, {user_name}.\n Ссылка для оплаты Вашего заказа: {pay_url}")

    print("="*40 + "\n")
    print("Ожидаем оплаты...")
    status_url = f"https://api.monobank.ua/api/merchant/invoice/status?invoiceId={invoice_id_hold}"
    
    start_time = time.time()
    
    while time.time() - start_time < timeout_seconds:
        # Запрашиваем статус
        status_res = requests.get(status_url, headers=headers).json()
        current_status = status_res.get("status")

        print(f"DEBUG: {current_status}")

        if current_status == "hold":
            telegram.send_push_notification(telegram_id, f"{user_name}, благодорим Вас за оплату заказа. Он уже в обработке!")
            # Возвращаем полный ответ
            return {
                "hold": True, "invoice_id": invoice_id_hold
            }

        elif current_status in ["failure", "expired"]:
            telegram.send_push_notification(telegram_id, f"{user_name}, к сожалению, нам не удалось провести платеж. Причина: {fail_reason}")
            return False

        # Ждем 3 секунды перед следующей проверкой
        print(".", end="", flush=True)
        time.sleep(3)

    telegram.send_push_notification(telegram_id, f"{user_name}, к сожалению, время для оплаты истекло. Повторите попытку.")
    return {"success": False, "status": "timeout"}

def finalize_hold(invoice_id: str, amount_uah: float = None):
    url = "https://api.monobank.ua/api/merchant/invoice/finalize"

    headers = {
        "X-Token": MONO_TOKEN,
        "Content-Type": "application/json"
    }

    payload = {
        "invoiceId": str(invoice_id).strip()
    }

    if amount_uah is not None:
        payload["amount"] = int(round(float(amount_uah) * 100))

    res = requests.post(url, json=payload, headers=headers)
    data = res.json()

    if res.status_code == 200:
        print(f"[SUCCESS]: Холд финализирован для invoice_id: '{payload['invoiceId']}'")
        return True
    else:
        # При ошибке явно выводим ID, отправленный payload и ответ банка
        print(f"\n❌ [ERROR FINALIZE]: Не удалось финализировать invoice_id: '{payload['invoiceId']}'")
        print(f"    ├─ Status Code: {res.status_code}")
        print(f"    ├─ Sent Payload: {payload}")
        print(f"    └─ Mono Response: {data}\n")
        return False