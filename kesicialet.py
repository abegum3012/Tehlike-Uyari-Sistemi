import cv2
import os
from pathlib import Path
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

# Python dosyasının bulunduğu klasör
BASE_DIR = Path(__file__).resolve().parent

# Olası video yolları
possible_paths = [
    BASE_DIR / "kesici.mp4",
    BASE_DIR / "kesicialet.mp4",
    BASE_DIR / "videos" / "kesici.mp4",
    BASE_DIR / "videos" / "kesicialet.mp4",
    BASE_DIR / " video" / "kesici.mp4",
    BASE_DIR / " videos" / "kesici.mp4",
]

video_path = None

for path in possible_paths:
    if path.exists():
        video_path = str(path)
        break

if video_path is None:
    print("Video bulunamadi!")
    print("Lutfen videoyu su klasore koy:")
    print(BASE_DIR)
    print("Ya da videos klasorune koyup adini kesici.mp4 yap.")
    exit()

print("Kullanilan video:", video_path)

cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Video acilamadi!")
    exit()

fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

if fps == 0:
    fps = 25

out_path = str(BASE_DIR / "output_risk.mp4")
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(out_path, fourcc, fps, (width, height))

frame_count = 0
risk_yazildi = False
while True:
    ret, frame = cap.read()

    if not ret:
        break

    frame_count += 1

    results = model(frame, verbose=False)[0]
    person_detected = False

    for box in results.boxes:
        cls_id = int(box.cls[0])
        label = model.names[cls_id]
        conf = float(box.conf[0])

        if label == "person" and conf > 0.4:
            person_detected = True

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # KIRMIZI KUTU
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 4)

            # KIRMIZI YAZI ARKASI
            cv2.rectangle(frame, (x1, y1 - 40), (x1 + 220, y1), (0, 0, 255), -1)

            # ŞÜPHELİ KİŞİ YAZISI
            cv2.putText(
                frame,
                "SUPHELI KISI",
                (x1 + 10, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )
    if person_detected:
        cv2.rectangle(frame, (0, 0), (width, 55), (0, 0, 255), -1)

        cv2.putText(
            frame,
            "TEHLIKE TESPIT EDILDI",
            (10, 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 255),
            3
        )

        if not risk_yazildi:
            print("""
    Risk Seviyesi: Yüksek

    Açıklama:
    Görüntüde şüpheli hareket sergileyen kişi tespit edilmiştir.

    Öneri:
    Bölge güvenlik personeli tarafından kontrol edilmeli ve durum izlenmelidir.
    """)

            risk_yazildi = True
    cv2.putText(
        frame,
        f"Frame: {frame_count}",
        (10, height - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )

    out.write(frame)
    cv2.imshow("Guvenlik Kamerasi", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
out.release()
cv2.destroyAllWindows()

print("Islem tamamlandi!")
print("Kaydedilen video:", out_path)