import cv2
from pyzbar.pyzbar import decode
import os

os.environ["QT_LOGGING_RULES"] = "*=false"

def scan():
    # Используем V4L2 backend явно для Linux, чтобы быстрее стартовало
    cap = cv2.VideoCapture("/dev/video2", cv2.CAP_V4L2)
    
    # 1. Задаем меньшее разрешение кадра (камера будет отдавать поток быстрее)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # Включаем MJPG вместо сырого YUYV (сильно снижает задержку на USB 2.0)
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))

    cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
    cap.set(cv2.CAP_PROP_EXPOSURE, -6)

    print("Сканер запущен!")

    # Инициализируем окно
    window_name = "SamoKassa SCANER"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 640, 350)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 1. Перевод в серошкальное
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 2. Быстрый CLAHE
        enhanced = clahe.apply(gray)

        # 3. Декодируем ТОЛЬКО обработанный кадр (одним проходом)
        decoded = decode(enhanced)

        if decoded:
            for obj in decoded:
                data = obj.data.decode('utf-8')
                print(f"\nТекст: {data}\n")

            cap.release()
            cv2.destroyAllWindows()
            return data

        # Выводим уменьшенное окно
        cv2.imshow(window_name, enhanced)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    scan()