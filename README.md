# Jam Analog Python

Jam analog dengan jarum jam, menit, dan detik yang berjalan real-time, dilengkapi latar belakang yang berubah otomatis (gelap saat malam, terang saat siang) beserta ikon matahari/bulan.

Tersedia dua versi:

| File | Deskripsi |
|---|---|
| `jam_analog.py` | Versi dekoratif — bintang & planet ditampilkan sebagai hiasan visual (posisi tidak akurat secara astronomi). |
| `jam_analog_akurat.py` | Versi akurat — fase bulan dan daftar planet yang sedang terlihat dihitung dari data astronomi asli (via library `skyfield`). |

## Fitur

- Jarum jam, menit, detik bergerak real-time (update tiap detik).
- Tema latar otomatis:
  - **Malam** (18:00–05:59): latar gelap, ikon bulan.
  - **Siang** (06:00–17:59): latar terang, ikon matahari.
- Tanggal & jam digital ditampilkan di bawah jam analog.
- *(Versi akurat)* Fase bulan asli (Bulan Baru, Sabit, Kuartal, Purnama, dst).
- *(Versi akurat)* Daftar planet (Merkurius–Saturnus) yang sedang di atas horizon, lengkap arah kompas dan ketinggiannya di langit.

## Instalasi

### Versi dekoratif (`jam_analog.py`)
Tidak perlu instalasi tambahan — hanya menggunakan library bawaan Python (`tkinter`, `math`, `time`, `random`).

```bash
python jam_analog.py
```

### Versi akurat (`jam_analog_akurat.py`)
Perlu library `skyfield`:

```bash
pip install skyfield
python jam_analog_akurat.py
```

> Saat pertama kali dijalankan, `skyfield` akan otomatis mengunduh file data astronomi `de421.bsp` (~17 MB) dari NASA/JPL. Pastikan ada koneksi internet saat run pertama — setelah itu file tersimpan lokal dan tidak perlu diunduh ulang.

## Konfigurasi Lokasi (versi akurat)

Perhitungan planet yang terlihat bergantung pada lokasi pengamat. Ubah koordinat berikut di bagian atas `jam_analog_akurat.py` sesuai lokasimu:

```python
LINTANG = -1.4748   # Latitude
BUJUR = 124.8421    # Longitude
```

## Persyaratan

- Python 3.8+
- `tkinter` (biasanya sudah termasuk dalam instalasi Python standar)
- `skyfield` (khusus versi akurat)

## Catatan

- Batas waktu siang/malam (jam 06:00 dan 18:00) bisa diubah di fungsi `is_malam()`.
- Data langit pada versi akurat di-refresh tiap 10 menit untuk menghemat komputasi, bukan tiap detik.