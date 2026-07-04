import tkinter as tk
from tkinter import messagebox
import subprocess
import threading
import sys
import random
from datetime import datetime

root = tk.Tk()
root.title("Yerel Yapay Zeka Destekli Güvenlik Kontrol Paneli")
root.geometry("1550x850")
root.configure(bg="#0f172a")

camera_cards = {}
risk_priority = {"Düşük": 1, "Orta": 2, "Yüksek": 3}
current_highest = {"level": 0}

counts = {
    "toplam": 0,
    "yuksek": 0,
    "orta": 0,
    "dusuk": 0
}


def saat():
    return datetime.now().strftime("%H:%M:%S")


def renk_ver(risk):
    if risk == "Yüksek":
        return "#dc2626"
    if risk == "Orta":
        return "#ca8a04"
    if risk == "Düşük":
        return "#16a34a"
    if risk == "Analiz":
        return "#f59e0b"
    return "#334155"


def kart_rengi_degistir(camera_id, renk, durum):
    card = camera_cards[camera_id]["card"]
    status = camera_cards[camera_id]["status"]
    title = camera_cards[camera_id]["title"]

    card.config(bg=renk)
    status.config(bg=renk, text=durum)
    title.config(bg=renk)


def log_ekle(metin):
    log_area.insert(tk.END, f"[{saat()}] {metin}\n\n")
    log_area.see(tk.END)


def sayac_guncelle():
    counter_label.config(
        text=f"Toplam Uyarı: {counts['toplam']}\n"
             f"Yüksek Risk: {counts['yuksek']}\n"
             f"Orta Risk: {counts['orta']}\n"
             f"Düşük Risk: {counts['dusuk']}"
    )


def en_yuksek_guncelle(camera_name, senaryo, risk, aciklama):
    seviye = risk_priority[risk]

    if seviye >= current_highest["level"]:
        current_highest["level"] = seviye

        highest_label.config(
            text=f"EN YÜKSEK RİSK\n\n"
                 f"{camera_name}\n"
                 f"{senaryo}\n\n"
                 f"Risk Seviyesi: {risk}\n\n"
                 f"{aciklama}"
        )


def panel_temizle():
    log_area.delete("1.0", tk.END)

    counts["toplam"] = 0
    counts["yuksek"] = 0
    counts["orta"] = 0
    counts["dusuk"] = 0
    current_highest["level"] = 0

    sayac_guncelle()

    highest_label.config(
        text="EN YÜKSEK RİSK\n\nHenüz risk algılanmadı."
    )

    for camera_id in camera_cards:
        kart_rengi_degistir(camera_id, "#334155", "DURUM: BEKLEMEDE")


def analizi_calistir(camera_id, camera_name, senaryo, dosya, risk, aciklama, oneri):
    def islem():
        try:
            kart_rengi_degistir(camera_id, renk_ver("Analiz"), "DURUM: ANALİZ EDİLİYOR")
            log_ekle(f"{camera_name} - {senaryo} analizi başlatıldı.")

            sonuc = subprocess.run(
                [sys.executable, dosya],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

            if sonuc.returncode != 0:
                kart_rengi_degistir(camera_id, "#7f1d1d", "DURUM: HATA")
                log_ekle(f"{camera_name} çalışırken hata oluştu:\n{sonuc.stderr}")
                return

            kart_rengi_degistir(camera_id, renk_ver(risk), f"DURUM: {risk.upper()} RİSK")

            counts["toplam"] += 1

            if risk == "Yüksek":
                counts["yuksek"] += 1
            elif risk == "Orta":
                counts["orta"] += 1
            else:
                counts["dusuk"] += 1

            sayac_guncelle()
            en_yuksek_guncelle(camera_name, senaryo, risk, aciklama)

            log_ekle(
                f"RİSK ALGILANDI: {camera_name} - {senaryo}\n"
                f"Risk Seviyesi: {risk}\n"
                f"Açıklama: {aciklama}\n"
                f"Öneri: {oneri}"
            )

        except Exception as e:
            kart_rengi_degistir(camera_id, "#7f1d1d", "DURUM: HATA")
            messagebox.showerror("Hata", str(e))

    threading.Thread(target=islem, daemon=True).start()


def kamera_karti(parent, camera_id, camera_name, senaryo, dosya, risk, aciklama, oneri, row, col):
    card = tk.Frame(
        parent,
        bg="#334155",
        width=360,
        height=230,
        highlightbackground="#e5e7eb",
        highlightthickness=2
    )
    card.grid(row=row, column=col, padx=25, pady=25)
    card.grid_propagate(False)

    title = tk.Label(
        card,
        text=f"{camera_name}\n{senaryo}",
        font=("Arial", 18, "bold"),
        bg="#334155",
        fg="white"
    )
    title.pack(pady=22)

    status = tk.Label(
        card,
        text="DURUM: BEKLEMEDE",
        font=("Arial", 12, "bold"),
        bg="#334155",
        fg="#ecfdf5"
    )
    status.pack(pady=8)

    button = tk.Button(
        card,
        text="Analizi Başlat",
        font=("Arial", 12, "bold"),
        bg="#2563eb",
        fg="white",
        activebackground="#1d4ed8",
        activeforeground="white",
        width=20,
        height=2,
        command=lambda: analizi_calistir(
            camera_id, camera_name, senaryo, dosya, risk, aciklama, oneri
        )
    )
    button.pack(pady=18)

    camera_cards[camera_id] = {
        "card": card,
        "title": title,
        "status": status
    }


header = tk.Frame(root, bg="#0f172a")
header.pack(fill="x", pady=18)

tk.Label(
    header,
    text="YEREL YAPAY ZEKÂ DESTEKLİ GÜVENLİK KONTROL MERKEZİ",
    font=("Arial", 25, "bold"),
    bg="#0f172a",
    fg="white"
).pack()

tk.Label(
    header,
    text="Local Çalışma Modu | İnternet Gerektirmez | Kamera Senaryoları Üzerinden Risk Analizi",
    font=("Arial", 12),
    bg="#0f172a",
    fg="#cbd5e1"
).pack(pady=5)

main = tk.Frame(root, bg="#0f172a")
main.pack(fill="both", expand=True)

left = tk.Frame(main, bg="#0f172a")
left.pack(side="left", fill="both", expand=True, padx=30)

right = tk.Frame(main, bg="#1e293b", width=430)
right.pack(side="right", fill="y", padx=15, pady=10)
right.pack_propagate(False)

grid = tk.Frame(left, bg="#0f172a")
grid.pack()

kamera_karti(
    grid, "cam1", "CAMERA 1", "KAVGA TESPİTİ", "kavga.py", "Yüksek",
    "Kişilerin birbirine çok yakın olduğu ve kavga/şiddet şüphesi oluştuğu tespit edilmiştir.",
    "Bölge güvenlik personeli tarafından kontrol edilmeli ve durum yakından izlenmelidir.",
    0, 0
)

kamera_karti(
    grid, "cam2", "CAMERA 2", "BAYILMA / DÜŞME TESPİTİ", "bayılma.py", "Yüksek",
    "Bir kişinin yerde hareketsiz veya yatay pozisyonda olduğu tespit edilmiştir.",
    "Görevli personel bölgeye yönlendirilmeli ve kişinin sağlık durumu kontrol edilmelidir.",
    0, 1
)

kamera_karti(
    grid, "cam3", "CAMERA 3", "ZORBALIK TESPİTİ", "zorbalık.py", "Orta",
    "Birden fazla kişi arasında zorbalık ihtimali oluşturabilecek yakın temas tespit edilmiştir.",
    "Durum güvenlik personeli tarafından takip edilmeli ve gerekli görülürse müdahale edilmelidir.",
    1, 0
)

kamera_karti(
    grid, "cam4", "CAMERA 4", "KAPKAÇ TESPİTİ", "kapkac.py", "Orta",
    "Şüpheli kişi ve çanta/eşya etkileşimi kapkaç riski oluşturabilecek şekilde tespit edilmiştir.",
    "Bölge izlenmeli, şüpheli hareket devam ederse güvenlik personeli yönlendirilmelidir.",
    1, 1
)

kamera_karti(
    grid, "cam5", "CAMERA 5", "KESİCİ ALET ŞÜPHESİ", "kesicialet.py", "Yüksek",
    "Şüpheli kişi veya kesici alet taşıma ihtimali olan riskli durum tespit edilmiştir.",
    "Kişiye güvenli mesafeden yaklaşılmalı ve güvenlik birimi bilgilendirilmelidir.",
    0, 2
)

tk.Label(
    left,
    text="Renkler: Gri = Beklemede | Turuncu = Analiz Ediliyor | Sarı = Orta Risk | Kırmızı = Yüksek Risk",
    font=("Arial", 12, "bold"),
    bg="#0f172a",
    fg="#e5e7eb"
).pack(pady=8)

tk.Label(
    right,
    text="ANLIK GÜVENLİK PANELİ",
    font=("Arial", 18, "bold"),
    bg="#1e293b",
    fg="white"
).pack(pady=18)

highest_label = tk.Label(
    right,
    text="EN YÜKSEK RİSK\n\nHenüz risk algılanmadı.",
    font=("Arial", 12, "bold"),
    bg="#7f1d1d",
    fg="white",
    width=40,
    height=9,
    justify="center",
    wraplength=360
)
highest_label.pack(pady=10)

counter_label = tk.Label(
    right,
    text="Toplam Uyarı: 0\nYüksek Risk: 0\nOrta Risk: 0\nDüşük Risk: 0",
    font=("Arial", 12, "bold"),
    bg="#0f172a",
    fg="white",
    width=40,
    height=5,
    justify="left"
)
counter_label.pack(pady=10)

tk.Label(
    right,
    text="Olay Geçmişi",
    font=("Arial", 14, "bold"),
    bg="#1e293b",
    fg="white"
).pack(pady=5)

log_area = tk.Text(
    right,
    bg="#020617",
    fg="white",
    font=("Consolas", 10),
    width=46,
    height=16,
    wrap="word"
)
log_area.pack(padx=12, pady=5)

tk.Button(
    right,
    text="Paneli Temizle",
    font=("Arial", 12, "bold"),
    bg="#475569",
    fg="white",
    activebackground="#64748b",
    activeforeground="white",
    width=20,
    height=2,
    command=panel_temizle
).pack(pady=12)

tk.Label(
    root,
    text="Demo Modu: Sistem örnek video/fotoğraflar üzerinden local analiz yapar. İnternet bağlantısı gerekmez.",
    font=("Arial", 11),
    bg="#0f172a",
    fg="#cbd5e1"
).pack(pady=8)
def rastgele_risk_uret():

    kameralar = [
        ("cam1", "CAMERA 1 - KAVGA TESPİTİ"),
        ("cam2", "CAMERA 2 - BAYILMA / DÜŞME TESPİTİ"),
        ("cam3", "CAMERA 3 - ZORBALIK TESPİTİ"),
        ("cam4", "CAMERA 4 - KAPKAÇ TESPİTİ"),
        ("cam5", "CAMERA 5 - KESİCİ ALET ŞÜPHESİ")
    ]

    secilen = random.choice(kameralar)

    camera_id = secilen[0]
    mesaj = secilen[1]

    kart_rengi_degistir(
        camera_id,
        "#ca8a04",
        "DURUM: RİSK İHTİMALİ"
    )

    log_ekle(
        f"{mesaj} için risk ihtimali algılandı. Operatör analizi bekleniyor."
    )

    sure = random.randint(8000, 15000)

    root.after(sure, rastgele_risk_uret)


root.after(3000, rastgele_risk_uret)
root.mainloop()