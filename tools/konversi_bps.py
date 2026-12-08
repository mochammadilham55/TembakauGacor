import csv
import glob
import os
import re

FOLDER_PROYEK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLA_MASUKAN = os.path.join(FOLDER_PROYEK, "data", "bps", "bps_jember_curah_hujan_*.csv")
FILE_KELUARAN = os.path.join(FOLDER_PROYEK, "data", "iklim_jember.csv")
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]

KOLOM_NOMOR, KOLOM_KECAMATAN, KOLOM_STASIUN = 0, 1, 4
KOLOM_JANUARI, KOLOM_SETELAH_DESEMBER = 5, 17

def baca_tabel(path):

    with open(path, encoding="utf-8-sig", newline="") as f:
        semua_baris = list(csv.reader(f))

    data = {}
    kecamatan = None
    dilewati = []

    for baris in semua_baris:
        if len(baris) < KOLOM_SETELAH_DESEMBER:
            continue
        nomor = baris[KOLOM_NOMOR].strip()
        stasiun = baris[KOLOM_STASIUN].strip()
        if not nomor and not stasiun:
            continue

        if nomor.isdigit():
            kecamatan = baris[KOLOM_KECAMATAN].strip()
        if kecamatan is None or not stasiun:
            continue

        try:
            nilai = [float(x) for x in baris[KOLOM_JANUARI:KOLOM_SETELAH_DESEMBER]]
        except ValueError:
            dilewati.append(f"{kecamatan}/{stasiun}")
            continue

        stasiun_kecamatan = data.setdefault(kecamatan, {})
        stasiun_kecamatan.setdefault((stasiun, tuple(nilai)), nilai)

    hasil = {}
    for kec, stasiun_kecamatan in data.items():
        hasil[kec] = list(stasiun_kecamatan.values())
    return hasil, dilewati

def main():
    hasil = []
    for path in sorted(glob.glob(POLA_MASUKAN)):
        tahun = re.search(r"(\d{4})", os.path.basename(path)).group(1)
        data, dilewati = baca_tabel(path)
        sumber = (f"BPS Kabupaten Jember, Banyaknya Curah Hujan Menurut Kecamatan, Stasiun Pengukur, "
                  f"dan Bulan, {tahun} (jemberkab.bps.go.id; diakses 25-11-2026). Rata-rata stasiun per kecamatan.")

        for kecamatan, daftar_stasiun in data.items():
            for i, nama_bulan in enumerate(BULAN):
                total = sum(stasiun[i] for stasiun in daftar_stasiun)
                rata_rata = total / len(daftar_stasiun)
                hasil.append({
                    "tahun": tahun,
                    "wilayah": kecamatan,
                    "bulan": nama_bulan,
                    "curah_hujan_mm": round(rata_rata, 1),
                    "jumlah_stasiun": len(daftar_stasiun),
                    "status_data": "RESMI (BPS)",
                    "sumber": sumber,
                })

        jumlah_stasiun = sum(len(s) for s in data.values())
        print(f"{tahun}: {len(data)} kecamatan, {jumlah_stasiun} stasiun; dilewati: {dilewati}")

    with open(FILE_KELUARAN, "w", encoding="utf-8", newline="") as f:
        penulis = csv.DictWriter(f, fieldnames=list(hasil[0]))
        penulis.writeheader()
        penulis.writerows(hasil)
    print(f"{len(hasil)} baris -> {FILE_KELUARAN}")

if __name__ == "__main__":
    main()
