ATURAN = {"A": "F[+L]F[-L]A"}

def ekspansi(aksioma, aturan, iterasi):

    hasil = aksioma
    for _ in range(iterasi):
        hasil_baru = ""
        for huruf in hasil:
            hasil_baru += aturan.get(huruf, huruf)
        hasil = hasil_baru
    return hasil

def string_tembakau(iterasi, ada_bunga):
    hasil = ekspansi("A", ATURAN, iterasi)
    if ada_bunga:
        return hasil.replace("A", "M")
    return hasil.replace("A", "")
