from .util import clamp

MAX_HUJAN = 5000.0

ASUMSI = {
    "eto_mm_hari": 2.52,
    "hari_bulan": 30,
    "ambang_hujan_basah": 180.0,
    "batas_hujan_basah": 450.0,
}

# ET0 FAO Penman-Monteith rata-rata harian tiap bulan, AWS Sumbersari Jember,
# Juli 2022 - Juni 2023 (Fitriani dkk., 2024, JRPB 12(2):177-192, Tabel 3).
# Rata-rata 12 bulan 2,52 mm/hari dipakai pada mode slider (tanpa bulan).
ETO_BULANAN = {
    "Januari": 2.55, "Februari": 2.28, "Maret": 2.69, "April": 2.40,
    "Mei": 2.50, "Juni": 2.37, "Juli": 2.34, "Agustus": 2.81,
    "September": 2.89, "Oktober": 2.47, "November": 2.32, "Desember": 2.62,
}

# Jumlah hari tiap bulan; data BPS tahun 2023 dan 2025 bukan tahun kabisat.
HARI_BULAN = {
    "Januari": 31, "Februari": 28, "Maret": 31, "April": 30,
    "Mei": 31, "Juni": 30, "Juli": 31, "Agustus": 31,
    "September": 30, "Oktober": 31, "November": 30, "Desember": 31,
}

FASE = [
    {
        "nama": "Persemaian",
        "hari": "0–40 hari sejak sebar",
        "ciri": "Bibit tumbuh sampai 5 helai daun dengan tinggi 10–15 cm",
        "jumlah_daun": 5, "tinggi_dasar": 28, "panjang_daun_maks": 36,
        "tebal": 3, "skala": 2.0, "akar": 0.18, "kc": 0.35,
        "umur": (0, 40),
    },
    {
        "nama": "Pindah tanam",
        "hari": "0–30 hari setelah tanam",
        "ciri": "Bibit di lahan, disiram setiap hari sampai 30 hari setelah tanam",
        "jumlah_daun": 25, "tinggi_dasar": 150, "panjang_daun_maks": 80,
        "tebal": 5, "skala": 1.2, "akar": 0.55, "kc": 0.35,
        "umur": (40, 70),
    },
    {
        "nama": "Vegetatif",
        "hari": "30–47 hari setelah tanam",
        "ciri": "Batang meninggi dan daun bertambah sampai lengkap",
        "jumlah_daun": 36, "tinggi_dasar": 262, "panjang_daun_maks": 110,
        "tebal": 7, "skala": 1.0, "akar": 0.9, "kc": 0.75,
        "umur": (70, 87),
    },
    {
        "nama": "Panen daun",
        "hari": "47–70 hari setelah tanam",
        "ciri": "Daun dipetik bertahap setiap 2 hari, sekitar 10 kali petik (pemetikan belum digambarkan)",
        "jumlah_daun": 36, "tinggi_dasar": 262, "panjang_daun_maks": 110,
        "tebal": 7, "skala": 1.0, "akar": 1.0, "kc": 0.9,
        "umur": (87, 110),
    },
]

KECAMBAH = dict(FASE[0], jumlah_daun=2, tinggi_dasar=6, panjang_daun_maks=8, tebal=1.5, akar=0.03)

UMUR_MAKS = FASE[-1]["umur"][1]

KUNCI_TUMBUH = ("tinggi_dasar", "panjang_daun_maks", "tebal", "skala", "akar")

def lerp(a, b, t):
    return a + (b - a) * t

def fase_antara(fase, tumbuh):

    nomor = int(clamp(fase, 0, len(FASE) - 1))
    akhir = FASE[nomor]
    t = clamp(float(tumbuh), 0.0, 1.0)
    if t >= 1:
        return akhir
    awal = FASE[nomor - 1] if nomor > 0 else KECAMBAH

    hasil = dict(akhir)
    for kunci in KUNCI_TUMBUH:
        hasil[kunci] = lerp(awal[kunci], akhir[kunci], t)
    hasil["jumlah_daun"] = round(lerp(awal["jumlah_daun"], akhir["jumlah_daun"], t))
    return hasil

def fase_dari_umur(umur):

    for nomor, data_fase in enumerate(FASE):
        mulai, akhir = data_fase["umur"]
        if umur <= akhir or nomor == len(FASE) - 1:
            return nomor, clamp((umur - mulai) / (akhir - mulai), 0.0, 1.0)

def tentukan_kategori(vigor):
    if vigor >= 0.75:
        return "Baik"
    if vigor >= 0.45:
        return "Sedang"
    return "Rendah"

def et0_bulan(bulan=None):

    if bulan in ETO_BULANAN:
        return ETO_BULANAN[bulan], HARI_BULAN[bulan], f"ET0 {bulan}"
    return ASUMSI["eto_mm_hari"], ASUMSI["hari_bulan"], "ET0 rata-rata"

def buat_catatan(data_fase, kebutuhan_air, stres_kering, stres_basah, eto_hari, hari, label):
    catatan = [
        f"Kc FAO {data_fase['kc']:.2f}; ETc {kebutuhan_air:.0f} mm per {hari} hari "
        f"({label} Jember {eto_hari:.2f} mm/hari)."
    ]
    if stres_kering > 0:
        catatan.append("Hujan kurang dari kebutuhan air skenario; bukan pengukuran stres aktual.")
    elif stres_basah > 0:
        catatan.append("Hujan tinggi: tekanan basah visual berdasarkan ambang asumsi, bukan model drainase.")
    else:
        catatan.append("Tidak ada tekanan air pada skenario ini; bukan jaminan kondisi tanaman aktual.")

    return catatan

def hitung_kondisi(fase, hujan, bulan=None):

    nomor_fase = int(clamp(fase, 0, len(FASE) - 1))
    data_fase = FASE[nomor_fase]
    hujan = clamp(float(hujan), 0, MAX_HUJAN)

    eto_hari, hari, label = et0_bulan(bulan)
    et0_sebulan = round(eto_hari * hari, 2)
    kebutuhan_air = data_fase["kc"] * et0_sebulan

    faktor_air = clamp(hujan / kebutuhan_air, 0.0, 1.0)
    stres_kering = 1.0 - faktor_air

    ambang = ASUMSI["ambang_hujan_basah"]
    batas = ASUMSI["batas_hujan_basah"]
    stres_basah = clamp((hujan - ambang) / (batas - ambang), 0.0, 1.0)

    vigor = 1.0 - max(stres_kering, stres_basah)
    kategori = tentukan_kategori(vigor)
    kelayuan = clamp(0.9 * (1 - vigor), 0, 1)

    return {
        "fase": nomor_fase,
        "nama": data_fase["nama"],
        "hari": data_fase["hari"],
        "ciri": data_fase["ciri"],
        "faktor_air": round(faktor_air, 3),
        "kc": data_fase["kc"],
        "bulan": bulan if bulan in ETO_BULANAN else None,
        "eto_mm_hari": eto_hari,
        "hari_bulan": hari,
        "eto_skenario_mm": et0_sebulan,
        "etc_skenario_mm": round(kebutuhan_air, 2),
        "model_air": "fao_kc_skenario_bulanan",
        "vigor": round(vigor, 3),
        "stres_kering": round(stres_kering, 3),
        "stres_basah": round(stres_basah, 3),
        "stres": round(1 - vigor, 3),
        "indeks_kondisi": int(round(100 * vigor)),
        "jumlah_daun": data_fase["jumlah_daun"],
        "mutu": kategori,
        "kategori_simulasi": kategori,
        "wilt": round(kelayuan, 3),
        "catatan": buat_catatan(data_fase, kebutuhan_air, stres_kering, stres_basah, eto_hari, hari, label),
    }
