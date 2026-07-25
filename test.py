def total_sums(basket_sum, event_discount_sum_for_check, total_bonus_for_check, bonus_sum_for_check):

        global payment_status
        payment_status = False 

        print(f"Сумма без скидки: {basket_sum:.2f}грн")
        medium_sum = basket_sum
        if active_event != 999:
            print(f"Сумму со скидкой без ПДВ: {event_discount_sum_for_check:.2f} грн")
            print(f"Скидка: {events.events_list[active_event].screen_discount:.2f}%")
            medium_sum = event_discount_sum_for_check
            print(f"Сумма со скидкой и ПДВ: {medium_sum * 1.2:.2f}грн")
            print(f"ПДВ (20%): {medium_sum * 0.2}грн")

        print(f"Сумма с ПДВ: {medium_sum * 1.2:.2f}грн")
        print(f"ПДВ (20%): {medium_sum * 0.2}грн")
        if user_discount_card_in_session != "0000 0000":

            if total_bonus_for_check > medium_sum:
                total_bonus_for_check = medium_sum

            if total_bonus_for_check < 0:
                total_bonus_for_check = 0    

            print(f"Списано бонусов: {total_bonus_for_check}")
            print(f"Начислено бонусов: {bonus_sum_for_check}")
            
            total_sum = medium_sum - total_bonus_for_check

            if total_sum <= 0:
                total_sum = 1

            print(f"Итоговая сумма: {total_sum * 1.2:.2f}грн")
        else:
            total_sum = medium_sum

            print(f"Итоговая сумма: {total_sum * 1.2:.2f}грн")  

        mono_result = mono_api.mono_pay(float(total_sum * 1.2), check_number)
        if invoice_value == "0":
            if mono_result:
                global user_bank_name

                user_bank_name = mono_result["paymentInfo"]["paymentSystem"]
                user_payment_card = mono_result["paymentInfo"]["maskedPan"]
                print(f"[DEBUG] Платёжная система: {user_bank_name}")

                payment_status = True

                check_register(check_number, user_id_in_session, basket, total_sum * 1.2, user_payment_card)
             
            else:
                print("Ошибка оплаты.") 

        if payment_status == True:
            email_send_choice = input("Отправить чек на электронную почту?: ").strip().lower()

            if email_send_choice == "да":
                user_email = user_mail_in_session

                emails.send_mail(user_email, basket_sum, total_sum, float(user_bonus_in_session), total_sum * 1.2, basket, user_payment_card, user_bank_name, "visa", check_number)

            else:
                pass         