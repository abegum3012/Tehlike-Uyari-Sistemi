import cv2
from ultralytics import YOLO
import time

video_path = r"C:\Users\Ş.Emrah\PycharmProjects\PythonProject3\ videos\bayilma.mp4"

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(video_path)
risk_yazildi = False
if not cap.isOpened():
    print("Video açılamadı! Dosya yolunu kontrol et.")
    exit()

while True:
    ret, frame = cap.read()

    if not ret:
        print("Video bitti.")
        break

    results = model(frame)

    fall_count = 0

    for result in results:
        for box in result.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])

            if cls == 0 and conf > 0.50:
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                width = x2 - x1
                height = y2 - y1

                # Sadece bu kişiye özel bayılma kontrolü
                is_fallen = width > height * 1.8 and y2 > frame.shape[0] * 0.60

                if is_fallen:
                    fall_count += 1
                    color = (0, 0, 255)
                    label = "Bayilma Suphesi"
                else:
                    color = (0, 255, 0)
                    label = "Kisi"

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)

                cv2.putText(
                    frame,
                    label,
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

    if fall_count > 0:
        cv2.putText(
            frame,
            f"UYARI: {fall_count} kisi icin bayilma/dusme suphesi!",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            3
        )

        if not risk_yazildi:
            print("""
    Risk Seviyesi: Yüksek

    Açıklama:
    Görüntüde bir kişinin yerde hareketsiz veya yatay pozisyonda olduğu tespit edilmiştir. Bayılma veya düşme şüphesi oluşmuştur.

    Öneri:
    Bölgeye görevli personel yönlendirilmeli ve kişinin sağlık durumu kontrol edilmelidir.
    """)

            risk_yazildi = True

    cv2.imshow("Bayilma Tespit Sistemi", frame)

    if cv2.waitKey(25) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()