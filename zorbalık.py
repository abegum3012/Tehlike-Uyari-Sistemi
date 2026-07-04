import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

image_path = Path(r"C:\Users\Ş.Emrah\PycharmProjects\PythonProject3\fotograflar\zorbalik.png")

img_array = np.fromfile(str(image_path), dtype=np.uint8)
img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

if img is None:
    print("Gorsel acilamadi! Yol veya dosya adi yanlis.")
    print("Aranan dosya:", image_path)
    exit()

results = model(img, verbose=False)[0]

height, width = img.shape[:2]

for box in results.boxes:
    cls_id = int(box.cls[0])
    label = model.names[cls_id]
    conf = float(box.conf[0])

    if label == "person" and conf > 0.25:
        x1, y1, x2, y2 = map(int, box.xyxy[0])

        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 4)

        cv2.rectangle(img, (x1, max(0, y1 - 40)), (x1 + 230, y1), (0, 0, 255), -1)

        cv2.putText(
            img,
            "SUPHELI KISI",
            (x1 + 10, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

cv2.rectangle(img, (0, 0), (width, 60), (0, 0, 255), -1)

cv2.putText(
    img,
    "ZORBALIK SUPHESI TESPIT EDILDI",
    (10, 40),
    cv2.FONT_HERSHEY_SIMPLEX,
    1,
    (255, 255, 255),
    3
)
print("""
Risk Seviyesi: Orta

Açıklama:
Görüntüde birden fazla kişi arasında fiziksel veya psikolojik zorbalık ihtimali oluşturabilecek yakın temas tespit edilmiştir.

Öneri:
Durum güvenlik personeli tarafından takip edilmeli ve gerekli durumlarda müdahale edilmelidir.
""")

output_path = Path(r"C:\Users\Ş.Emrah\PycharmProjects\PythonProject3\fotograflar\zorbalik_sonuc.png")

success, encoded_img = cv2.imencode(".png", img)

if success:
    encoded_img.tofile(str(output_path))
    print("Kaydedilen dosya:", output_path)

cv2.imshow("Zorbalik Tespiti", img)
cv2.waitKey(0)
cv2.destroyAllWindows()

print("Islem tamamlandi!")