import cv2
from pyzbar.pyzbar import decode
import os
os.environ["QT_LOGGING_RULES"] = "*=false"


def scan():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
    cap.set(cv2.CAP_PROP_EXPOSURE, -6)

    print("Сканер запущен!")

    # Создаем адаптивный увеличитель контраста (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 1. В оттенки серого
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 2. Выравниваем локальный контраст (проявляет детали на слепящем белом фоне)
        enhanced = clahe.apply(gray)

        # 3. Пробуем декодировать обычный ч/б и контрастный кадры
        decoded = decode(gray) or decode(enhanced)

        if decoded:
            for obj in decoded:
                data = obj.data.decode('utf-8')
                print(f"\nТекст: {data}\n")
                
                # Отрисовка
                pts = obj.polygon
                if len(pts) == 4:
                    pts = [(p.x, p.y) for p in pts]
                    for i in range(4):
                        cv2.line(frame, pts[i], pts[(i+1)%4], (0, 255, 0), 3)    

            cap.release()
            cv2.destroyAllWindows()

            return data                    

        # Показываем контрастный кадр, чтобы увидеть отличие
        cv2.imshow("Original (With overlay)", frame)
        cv2.imshow("Enhanced for Screen Scan", enhanced)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

    