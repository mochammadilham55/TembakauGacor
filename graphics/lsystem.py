ATURAN = {"A": "F[+L]F[-L]A"}

def ekspansi(aksioma, aturan, iterasi):

    hasil = aksioma
    for _ in range(iterasi):
        hasil_baru = ""
        for huruf in hasil:
            hasil_baru += aturan.get(huruf, huruf)
        hasil = hasil_baru
    return hasil

def string_tembakau(jumlah_daun):
    jumlah_daun = max(0, int(jumlah_daun))
    hasil = ekspansi("A", ATURAN, (jumlah_daun + 1) // 2).replace("A", "")
    if jumlah_daun % 2:
        akhir = hasil.rfind("[-L]")
        hasil = hasil[:akhir] + hasil[akhir + 4:]
    return hasil
