import os
from dotenv import load_dotenv

from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_API")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def promo_check(promo):
    response = (
        supabase.table("SamoKassaPROMO")
        .select("*")
        .eq("promo_code", promo)
        .execute()
    )
    
    promo_codes = response.data

    if promo_codes:
        now_promo = promo_codes[0]

    if now_promo.get("promo_is_used") == "Нет":
        print(f"Промо-код {promo} найден в базе и не использован!")

        response = (
            supabase.table("SamoKassaPROMO")
            .update({"promo_is_used": "Да"})
            .eq("promo_code", promo)
            .execute()
        )

        discount = now_promo.get("promo_discount")

        return True, discount

    elif now_promo.get("promo_is_used") == "Да":
        print(f"Промо-код {promo} найден в базе, но уже использован!")

        return False, discount

    else:
        print(f"Произошла ошибка валидации промо-кода {promo}! Повторите попытку.")   

        return False, discount