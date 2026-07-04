import cv2
from ultralytics import YOLO
import requests

# OLLAMA FONKSİYONU
def ollama_yorumla(olay):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2",
                "prompt": f"""
Sen bir güvenlik kamerası yapay zekâ destek sistemisin.
Aşağıdaki olayı kısa, net ve ciddi şekilde yorumla.

Olay: {olay}

Cevabın şu formatta olsun:
Risk Seviyesi:
Açıklama:
Öneri:
""",
                "stream": False
            },
            timeout=30
        )

        return response.json()["response"]

    except Exception:
        return "Ollama bağlantısı kurulamadı. Ollama açık mı kontrol et."


# YOLO MODELİ
model = YOLO("yolov8n.pt")
