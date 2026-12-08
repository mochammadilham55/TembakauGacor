from .util import clamp

MAX_HUJAN = 5000.0

ASUMSI = {
    "eto_mm_hari": 4.0,
    "hari_bulan": 30,
    "ambang_hujan_basah": 180.0,
    "batas_hujan_basah": 450.0,
    "ky_musim_fao": 0.9,
}

FASE = [
    {
        "nama": "Persemaian",
        "hari": "0-40 hari sebar",
        "ciri": "Bibit kecil dengan beberapa helai daun",
        "iterasi": 2, "tinggi_dasar": 28, "panjang_daun_maks": 36, "bunga": 0.0,
        "kuning_bawah": 0, "tebal": 3, "skala": 2.0, "akar": 0.18, "kc": 0.35, "layu_awal": 0.0,
        "umur": (0, 40),
    },
    {
        "nama": "Pindah tanam",
        "hari": "0-14 hari setelah tanam",
        "ciri": "Bibit baru di lahan, daun masih kecil dan mudah layu",
        "iterasi": 3, "tinggi_dasar": 46, "panjang_daun_maks": 54, "bunga": 0.0,
        "kuning_bawah": 0, "tebal": 4, "skala": 1.6, "akar": 0.3, "kc": 0.35, "layu_awal": 0.5,
        "umur": (40, 55),
    },
    {
        "nama": "Vegetatif",
        "hari": "15-45 hari setelah tanam",
        "ciri": "Batang meninggi, daun makin banyak dan lebar",
        "iterasi": 8, "tinggi_dasar": 175, "panjang_daun_maks": 92, "bunga": 0.0,
        "kuning_bawah": 0, "tebal": 6, "skala": 1.0, "akar": 0.65, "kc": 0.75, "layu_awal": 0.0,
        "umur": (55, 85),
    },
    {
        "nama": "Pembungaan dan pemangkasan",
        "hari": "45-65 hari setelah tanam",
        "ciri": "Bunga muncul di pucuk, lalu pucuk dipangkas",
        "iterasi": 12, "tinggi_dasar": 262, "panjang_daun_maks": 110, "bunga": 0.9,
        "kuning_bawah": 0, "tebal": 7, "skala": 1.0, "akar": 0.9, "kc": 1.1, "layu_awal": 0.0,
        "umur": (85, 105),
    },
    {
        "nama": "Pemasakan dan panen daun",
        "hari": "65-110 hari setelah tanam",
        "ciri": "Daun bawah menguning dan siap dipetik bertahap",
        "iterasi": 12, "tinggi_dasar": 255, "panjang_daun_maks": 106, "bunga": 0.0,
        "kuning_bawah": 6, "tebal": 7, "skala": 1.0, "akar": 1.0, "kc": 0.9, "layu_awal": 0.1,
        "umur": (105, 150),
    },
]

KECAMBAH = dict(FASE[0], iterasi=1, tinggi_dasar=6, panjang_daun_maks=8, tebal=1.5, akar=0.03)

UMUR_MAKS = FASE[-1]["umur"][1]

KUNCI_TUMBUH = ("tinggi_dasar", "panjang_daun_maks", "bunga", "tebal", "skala", "akar")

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
    hasil["iterasi"] = round(lerp(awal["iterasi"], akhir["iterasi"], t))
    hasil["kuning_bawah"] = round(lerp(awal["kuning_bawah"], akhir["kuning_bawah"], t))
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

def buat_catatan(nomor_fase, data_fase, kebutuhan_air, stres_kering, stres_basah, vigor):
    catatan = [
        f"Kc FAO {data_fase['kc']:.2f}; ETc skenario {kebutuhan_air:.0f} mm per 30 hari "
        f"(ET0 asumsi {ASUMSI['eto_mm_hari']:.1f} mm/hari)."
    ]
    if stres_kering > 0:
        catatan.append("Hujan kurang dari kebutuhan air skenario; bukan pengukuran stres aktual.")
    elif stres_basah > 0:
        catatan.append("Hujan tinggi: tekanan basah visual berdasarkan ambang asumsi, bukan model drainase.")
    else:
        catatan.append("Tidak ada tekanan air pada skenario ini; bukan jaminan kondisi tanaman aktual.")

    if nomor_fase == 1 and vigor < 0.6:
        catatan.append("Kelayuan pindah tanam merupakan parameter visual.")
    if nomor_fase == 4 and stres_basah > 0:
        catatan.append("Pada pemasakan daun, hujan berlebih dapat memengaruhi pemasakan; mutu daun tidak dihitung.")
    return catatan

def hitung_kondisi(fase, hujan):

    nomor_fase = int(clamp(fase, 0, len(FASE) - 1))
    data_fase = FASE[nomor_fase]
    hujan = clamp(float(hujan), 0, MAX_HUJAN)

    et0_sebulan = ASUMSI["eto_mm_hari"] * ASUMSI["hari_bulan"]
    kebutuhan_air = data_fase["kc"] * et0_sebulan

    faktor_air = clamp(hujan / kebutuhan_air, 0.0, 1.0)
    stres_kering = 1.0 - faktor_air

    ambang = ASUMSI["ambang_hujan_basah"]
    batas = ASUMSI["batas_hujan_basah"]
    stres_basah = clamp((hujan - ambang) / (batas - ambang), 0.0, 1.0)

    vigor = 1.0 - max(stres_kering, stres_basah)
    kategori = tentukan_kategori(vigor)
    kelayuan = clamp(data_fase["layu_awal"] + 0.9 * (1 - vigor), 0, 1)

    return {
        "fase": nomor_fase,
        "nama": data_fase["nama"],
        "hari": data_fase["hari"],
        "ciri": data_fase["ciri"],
        "faktor_air": round(faktor_air, 3),
        "kc": data_fase["kc"],
        "eto_skenario_mm": et0_sebulan,
        "etc_skenario_mm": round(kebutuhan_air, 2),
        "model_air": "fao_kc_skenario_bulanan",
        "vigor": round(vigor, 3),
        "stres_kering": round(stres_kering, 3),
        "stres_basah": round(stres_basah, 3),
        "stres": round(1 - vigor, 3),
        "indeks_kondisi": int(round(100 * vigor)),
        "jumlah_daun": 2 * data_fase["iterasi"],
        "mutu": kategori,
        "kategori_simulasi": kategori,
        "wilt": round(kelayuan, 3),
        "catatan": buat_catatan(nomor_fase, data_fase, kebutuhan_air, stres_kering, stres_basah, vigor),
    }
