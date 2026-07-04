import cv2
from ultralytics import YOLO
import os

image_path = "fotograflar/kapkac.jpeg"

print("Çalışılan klasör:", os.getcwd())
print("Dosya var mı:", os.path.exists(image_path))

img = cv2.imread(image_path)

if img is None:
    print("Fotoğraf açılamadı!")
    print("kapkac.jpeg dosyası bu klasörde olmalı:")
    print(os.getcwd())
    exit()

model = YOLO("yolov8n.pt")

results = model(img)
height, width = img.shape[:2]
bags = []
for result in results:
    for box in result.boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        name = model.names[cls]

        if name in ["handbag", "backpack", "suitcase"] and conf > 0.30:
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            bags.append((x1, y1, x2, y2))

            cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 3)

            cv2.putText(
                img,
                "CANTA TESPIT EDILDI",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 0, 0),
                2
            )

        if name == "person" and conf > 0.55:

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            area = (x2 - x1) * (y2 - y1)

            center_x = (x1 + x2) // 2

            if center_x < width * 0.25:
                continue

            if area < 50000:
                continue

            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 3)

            cv2.putText(
                img,
                "KISI TESPIT EDILDI",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )
            print("""
            Risk Seviyesi: Orta

            Açıklama:
            Görüntüde şüpheli hareket sergileyen kişi tespit edilmiştir. Kapkaç veya ani müdahale riski oluşabilir.

            Öneri:
            Bölge güvenlik personeli tarafından izlenmeli ve gerekli durumlarda müdahale edilmelidir.
            """)

cv2.imwrite("sonuc.jpg", img)
print("Sonuç kaydedildi: sonuc.jpg")

cv2.imshow("Kapkac Tespit Sistemi", img)
cv2.waitKey(0)
cv2.destroyAllWindows()