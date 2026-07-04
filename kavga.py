import cv2
from ultralytics import YOLO
import math
import requests
def ollama_yorumla(olay):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2",
                "prompt": f"""
        Sen profesyonel bir güvenlik kamerası analiz yapay zekâsısın.

        Kurallar:
        - Sadece düzgün Türkçe kullan.
        - İngilizce kelime kullanma.
        - Anlamsız cümle kurma.
        - Kısa ve resmi konuş.
        - Güvenlik raporu formatında cevap ver.

        Olay:
        {olay}

        Cevap formatı:

        Risk Seviyesi: Düşük/Orta/Yüksek

        Açıklama:
        Kısa açıklama yaz.

        Öneri:
        Kısa güvenlik önerisi yaz.
        """,
                "stream": False
            },
            timeout=30
        )

        return response.json()["response"]

    except Exception:
        return "Ollama bağlantısı kurulamadı."
# FOTOĞRAF YOLU
image_path = "fotograflar/kavga.png"

model = YOLO("yolov8n.pt")

img = cv2.imread(image_path)

if img is None:
    print("Fotoğraf açılamadı!")
    exit()

results = model(img)

people = []

for result in results:
    for box in result.boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        name = model.names[cls]


        if cls == 0 and conf > 0.35:
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            people.append({
                "box": (x1, y1, x2, y2),
                "center": (center_x, center_y)
            })

            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(img, "KISI", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

violence_detected = False

for i in range(len(people)):
    for j in range(i + 1, len(people)):
        x1, y1 = people[i]["center"]
        x2, y2 = people[j]["center"]

        distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

        if distance < 180:
            violence_detected = True

            cv2.line(img, (x1, y1), (x2, y2), (0, 0, 255), 3)

if violence_detected:
    cv2.putText(img, "UYARI: SIDDET/KAVGA SUPHESI!",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                0.9, (0, 0, 255), 3)

    print("Şiddet/kavga şüphesi tespit edildi.")

    print("""
    Risk Seviyesi: Yüksek

    Açıklama:
    Görüntüde kişilerin birbirine çok yakın olduğu ve kavga/şiddet şüphesi oluştuğu tespit edilmiştir.

    Öneri:
    Bölge güvenlik personeli tarafından kontrol edilmeli ve durum yakından izlenmelidir.
    """)

else:
    print("Şiddet/kavga şüphesi bulunamadı.")
cv2.imwrite("kavga_sonuc.jpg", img)

# Görseli büyüt
img_buyuk = cv2.resize(img, None, fx=3, fy=3)

cv2.imshow("Kavga Tespit Sistemi", img_buyuk)
cv2.waitKey(0)
cv2.destroyAllWindows()
cv2.destroyAllWindows()