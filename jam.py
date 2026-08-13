import tkinter as tk
import math
from time import strftime, localtime
from datetime import datetime, timezone

from skyfield.api import load, wgs84
from skyfield import almanac

# ================== KONFIGURASI ==================
LEBAR = 460
TINGGI = 460
PUSAT_X = LEBAR // 2
PUSAT_Y = TINGGI // 2 - 20
RADIUS = 160

# Lokasi pengamat (ubah sesuai lokasi kamu)
LINTANG = -1.4748   # Manado
BUJUR = 124.8421

# ================== SETUP SKYFIELD ==================
# de421.bsp akan otomatis terdownload sekali saat pertama dijalankan (~17MB)
ts = load.timescale()
eph = load('de421.bsp')
bumi = eph['earth']
observer = wgs84.latlon(LINTANG, BUJUR)

PLANET_EPH = {
    "Merkurius": "mercury",
    "Venus": "venus",
    "Mars": "mars",
    "Jupiter": "jupiter barycenter",
    "Saturnus": "saturn barycenter",
}
PLANET_WARNA = {
    "Merkurius": "#b1b1b1",
    "Venus": "#f7d488",
    "Mars": "#e07a5f",
    "Jupiter": "#d9a066",
    "Saturnus": "#e8c39e",
}

def hitung_data_langit():
    """Hitung fase bulan & planet yang sedang di atas horizon (real)."""
    t = ts.now()

    # --- fase bulan ---
    sudut_fase = almanac.moon_phase(eph, t).degrees  # 0=baru, 180=purnama

    if sudut_fase < 10 or sudut_fase > 350:
        nama_fase = "Bulan Baru"
    elif sudut_fase < 80:
        nama_fase = "Sabit Awal"
    elif sudut_fase < 100:
        nama_fase = "Kuartal Awal"
    elif sudut_fase < 170:
        nama_fase = "Cembung Awal"
    elif sudut_fase < 190:
        nama_fase = "Purnama"
    elif sudut_fase < 260:
        nama_fase = "Cembung Akhir"
    elif sudut_fase < 280:
        nama_fase = "Kuartal Akhir"
    else:
        nama_fase = "Sabit Akhir"

    fraksi_terang = (1 - math.cos(math.radians(sudut_fase))) / 2  # 0-1

    # --- planet yang sedang di atas horizon ---
    planet_terlihat = []
    pengamat = (bumi + observer).at(t)
    for nama, key in PLANET_EPH.items():
        objek = eph[key]
        astro = pengamat.observe(objek).apparent()
        alt, az, _ = astro.altaz()
        if alt.degrees > 0:  # di atas horizon = berpotensi terlihat
            planet_terlihat.append((nama, alt.degrees, az.degrees))

    return nama_fase, fraksi_terang, planet_terlihat

def arah_kompas(azimuth):
    arah = ["Utara", "Timur Laut", "Timur", "Tenggara", "Selatan", "Barat Daya", "Barat", "Barat Laut"]
    idx = round(azimuth / 45) % 8
    return arah[idx]

# ================== GUI ==================
root = tk.Tk()
root.title("Jam Analog + Data Langit Akurat")
root.geometry(f"{LEBAR}x{TINGGI+140}")
root.resizable(False, False)

canvas = tk.Canvas(root, width=LEBAR, height=TINGGI, highlightthickness=0)
canvas.pack()

label_tanggal = tk.Label(root, font=("Consolas", 12))
label_tanggal.pack(pady=(2, 0))

label_langit = tk.Label(root, font=("Consolas", 10), justify="left")
label_langit.pack(pady=(6, 6))

# cache data langit, di-refresh tiap 10 menit saja (hemat komputasi)
data_langit_cache = {"fase": None, "fraksi": None, "planet": [], "update_terakhir": 0}

def refresh_data_langit():
    fase, fraksi, planet = hitung_data_langit()
    data_langit_cache["fase"] = fase
    data_langit_cache["fraksi"] = fraksi
    data_langit_cache["planet"] = planet
    root.after(10 * 60 * 1000, refresh_data_langit)  # ulang tiap 10 menit

def is_malam(jam):
    return jam >= 18 or jam < 6

def gambar_jam():
    canvas.delete("all")
    waktu = localtime()
    jam24 = waktu.tm_hour
    jam12 = jam24 % 12
    menit = waktu.tm_min
    detik = waktu.tm_sec
    malam = is_malam(jam24)

    if malam:
        warna_bg = "#0d1117"
        warna_lingkaran = "#c9d1d9"
        warna_jarum_jam = "#58a6ff"
        warna_jarum_menit = "#79c0ff"
        warna_jarum_detik = "#f85149"
        warna_teks = "#c9d1d9"
    else:
        warna_bg = "#fdf6e3"
        warna_lingkaran = "#333333"
        warna_jarum_jam = "#005f73"
        warna_jarum_menit = "#0a9396"
        warna_jarum_detik = "#ae2012"
        warna_teks = "#333333"

    root.configure(bg=warna_bg)
    canvas.configure(bg=warna_bg)
    label_tanggal.configure(bg=warna_bg, fg=warna_teks)
    label_langit.configure(bg=warna_bg, fg=warna_teks)

    # --- ikon matahari / bulan (fase akurat) ---
    px, py, r = LEBAR - 55, 50, 24
    if malam:
        fraksi = data_langit_cache["fraksi"] or 0.5
        canvas.create_oval(px-r, py-r, px+r, py+r, fill="#e6edf3", outline="")
        # tutupi sebagian sesuai fraksi terang bulan (perkiraan visual sederhana)
        geser = int((1 - fraksi) * r * 2 - r)
        if fraksi < 0.98:
            canvas.create_oval(px-r+geser, py-r, px+r+geser, py+r, fill=warna_bg, outline="")
    else:
        canvas.create_oval(px-r, py-r, px+r, py+r, fill="#f4a300", outline="")
        for i in range(8):
            sudut = math.radians(i * 45)
            x1 = px + (r+6)*math.cos(sudut); y1 = py + (r+6)*math.sin(sudut)
            x2 = px + (r+16)*math.cos(sudut); y2 = py + (r+16)*math.sin(sudut)
            canvas.create_line(x1, y1, x2, y2, fill="#f4a300", width=3, capstyle=tk.ROUND)

    # --- bintang dekorasi (hanya malam) ---
    if malam:
        import random
        rng = random.Random(42)
        for _ in range(30):
            bx = rng.randint(10, LEBAR-10)
            by = rng.randint(10, TINGGI-10)
            if math.hypot(bx-PUSAT_X, by-PUSAT_Y) > RADIUS+15:
                s = rng.choice([1,1,2])
                canvas.create_oval(bx-s, by-s, bx+s, by+s, fill="#e6edf3", outline="")

    # --- lingkaran jam ---
    canvas.create_oval(PUSAT_X-RADIUS, PUSAT_Y-RADIUS, PUSAT_X+RADIUS, PUSAT_Y+RADIUS, outline=warna_lingkaran, width=4)
    for angka in range(1, 13):
        sudut = math.radians(angka*30 - 90)
        x = PUSAT_X + (RADIUS-30)*math.cos(sudut)
        y = PUSAT_Y + (RADIUS-30)*math.sin(sudut)
        canvas.create_text(x, y, text=str(angka), font=("Consolas", 14, "bold"), fill=warna_lingkaran)
    for i in range(60):
        sudut = math.radians(i*6 - 90)
        x1 = PUSAT_X + (RADIUS-5)*math.cos(sudut); y1 = PUSAT_Y + (RADIUS-5)*math.sin(sudut)
        x2 = PUSAT_X + RADIUS*math.cos(sudut); y2 = PUSAT_Y + RADIUS*math.sin(sudut)
        canvas.create_line(x1, y1, x2, y2, fill=warna_lingkaran)

    sudut_jam = math.radians((jam12 + menit/60)*30 - 90)
    canvas.create_line(PUSAT_X, PUSAT_Y, PUSAT_X+RADIUS*0.5*math.cos(sudut_jam), PUSAT_Y+RADIUS*0.5*math.sin(sudut_jam), fill=warna_jarum_jam, width=6, capstyle=tk.ROUND)
    sudut_menit = math.radians((menit + detik/60)*6 - 90)
    canvas.create_line(PUSAT_X, PUSAT_Y, PUSAT_X+RADIUS*0.75*math.cos(sudut_menit), PUSAT_Y+RADIUS*0.75*math.sin(sudut_menit), fill=warna_jarum_menit, width=4, capstyle=tk.ROUND)
    sudut_detik = math.radians(detik*6 - 90)
    canvas.create_line(PUSAT_X, PUSAT_Y, PUSAT_X+RADIUS*0.85*math.cos(sudut_detik), PUSAT_Y+RADIUS*0.85*math.sin(sudut_detik), fill=warna_jarum_detik, width=2, capstyle=tk.ROUND)
    canvas.create_oval(PUSAT_X-6, PUSAT_Y-6, PUSAT_X+6, PUSAT_Y+6, fill=warna_jarum_detik, outline="")

    label_tanggal.config(text=f"{strftime('%A, %d %B %Y')}   {strftime('%H:%M:%S')}")

    # --- teks info langit akurat ---
    fase = data_langit_cache["fase"]
    planet = data_langit_cache["planet"]
    if fase is None:
        teks = "Menghitung data langit..."
    else:
        teks = f"Fase Bulan: {fase}\n"
        if planet:
            baris_planet = [f"{nama} ({arah_kompas(az)}, {alt:.0f}\u00b0)" for nama, alt, az in planet]
            teks += "Planet terlihat: " + ", ".join(baris_planet)
        else:
            teks += "Tidak ada planet yang sedang di atas horizon"
    label_langit.config(text=teks)

    root.after(1000, gambar_jam)

refresh_data_langit()
gambar_jam()
root.mainloop()