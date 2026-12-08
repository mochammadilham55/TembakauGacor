import math
import random

import cairo

from .lsystem import string_tembakau
from .scene import Node
from .util import clamp, mix, rgb255

HIJAU_PANGKAL = rgb255(66, 126, 50)
HIJAU_UJUNG = rgb255(124, 186, 80)
KUNING = rgb255(214, 196, 92)
COKLAT = rgb255(176, 150, 72)
HIJAU_BATANG = rgb255(70, 118, 48)
HIJAU_TANGKAI_BUNGA = rgb255(70, 120, 50)
MERAH_MUDA_BUNGA = rgb255(240, 150, 176)
KUNING_BENANG_SARI = rgb255(255, 230, 120)

class Ruas(Node):

    def __init__(self, panjang, lebar_bawah, lebar_atas, warna, rot):
        super().__init__("Ruas", rot=rot, tip=(0, -panjang))
        self.panjang = panjang
        self.lebar_bawah = lebar_bawah
        self.lebar_atas = lebar_atas
        self.warna = warna

    def draw(self, ctx):
        ctx.move_to(-self.lebar_bawah / 2, 0)
        ctx.line_to(-self.lebar_atas / 2, -self.panjang)
        ctx.line_to(self.lebar_atas / 2, -self.panjang)
        ctx.line_to(self.lebar_bawah / 2, 0)
        ctx.close_path()
        ctx.set_source_rgb(*self.warna)
        ctx.fill()

class Daun(Node):

    def __init__(self, panjang, lengkung, kuning):
        super().__init__("Daun")
        self.panjang = panjang
        self.lengkung = lengkung
        self.kuning = kuning

    def draw(self, ctx):
        L = self.panjang
        b = self.lengkung
        w = L * 0.42

        ctx.move_to(0, 0)
        ctx.curve_to(w + b * .3, -L * .22, w * .95 + b * .8, -L * .68, b * 1.2, -L)
        ctx.curve_to(-w * .8 + b * .8, -L * .66, -w * .85 + b * .3, -L * .2, 0, 0)

        gradien = cairo.LinearGradient(0, 0, 0, -L)
        gradien.add_color_stop_rgb(0, *mix(HIJAU_PANGKAL, KUNING, self.kuning))
        gradien.add_color_stop_rgb(1, *mix(HIJAU_UJUNG, KUNING, self.kuning * 0.8))
        ctx.set_source(gradien)
        ctx.fill_preserve()

        ctx.set_source_rgba(0, 0.1, 0, 0.22)
        ctx.set_line_width(1)
        ctx.stroke()

        ctx.set_source_rgba(0.95, 1, 0.85, 0.7)
        ctx.set_line_width(max(1.0, L / 55))
        ctx.move_to(0, 0)
        ctx.curve_to(b * .3, -L * .4, b * .8, -L * .75, b * 1.2, -L)
        ctx.stroke()

        if L > 40:
            ctx.set_source_rgba(0.95, 1, 0.85, 0.35)
            ctx.set_line_width(1)
            for t in (.25, .45, .65, .82):
                yy = -L * t
                xx = b * 1.2 * t * t
                for arah in (-1, 1):
                    ctx.move_to(xx, yy)
                    ctx.line_to(xx + arah * w * .7 * (1 - t * .5), yy - L * .09)
                    ctx.stroke()

class Bunga(Node):

    def __init__(self, skala, seed):
        super().__init__("Bunga")
        self.skala = skala
        self.seed = seed

    def draw(self, ctx):
        acak = random.Random(self.seed)
        s = self.skala
        ujung_tangkai = []

        ctx.set_source_rgb(*HIJAU_TANGKAI_BUNGA)
        ctx.set_line_width(3 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(9):
            sudut = -math.pi / 2 + (i - 4) * .30
            panjang = (40 + acak.uniform(0, 22)) * s
            x = math.cos(sudut) * panjang
            y = math.sin(sudut) * panjang
            ctx.move_to(0, 0)
            ctx.curve_to(x * .3, y * .5, x * .8, y * .8, x, y)
            ctx.stroke()
            ujung_tangkai.append((x, y))

        for x, y in ujung_tangkai:
            for k in range(4):
                fx = x + acak.uniform(-9, 9) * s
                fy = y + acak.uniform(-9, 6) * s
                for p in range(5):
                    a = p * 2 * math.pi / 5 + k
                    ctx.arc(fx + math.cos(a) * 4.4 * s, fy + math.sin(a) * 4.4 * s, 3.9 * s, 0, 2 * math.pi)
                    ctx.set_source_rgb(*MERAH_MUDA_BUNGA)
                    ctx.fill()
                ctx.arc(fx, fy, 2.2 * s, 0, 2 * math.pi)
                ctx.set_source_rgb(*KUNING_BENANG_SARI)
                ctx.fill()

def bangun_tanaman(kondisi, data_fase, seed):

    acak = random.Random(seed)
    vigor = kondisi["vigor"]
    stres = kondisi["stres"]
    kelayuan = kondisi["wilt"]

    perintah = string_tembakau(data_fase["iterasi"], data_fase["bunga"] > 0)
    jumlah_ruas = max(1, perintah.count("F"))
    tinggi = data_fase["tinggi_dasar"] * (0.75 + 0.25 * vigor)
    panjang_ruas = tinggi / jumlah_ruas
    warna_batang = mix(HIJAU_BATANG, COKLAT, 0.5 * stres)

    akar_pohon = Node("Tanaman", sx=data_fase["skala"], sy=data_fase["skala"])
    node_sekarang = akar_pohon
    tumpukan = []
    sisi = 1
    ruas_ke = 0
    daun_ke = 0

    for huruf in perintah:
        posisi = ruas_ke / max(1, jumlah_ruas - 1)

        if huruf == "F":
            lebar = data_fase["tebal"] * (1 - 0.5 * posisi)
            panjang = panjang_ruas * acak.uniform(0.95, 1.05)
            miring = acak.uniform(-0.03, 0.03) * (1 + 2 * stres)
            ruas = Ruas(panjang, lebar * 1.1, lebar, warna_batang, miring)
            node_sekarang.add(ruas)
            node_sekarang = ruas
            ruas_ke += 1

        elif huruf in "+-":
            sisi = 1 if huruf == "+" else -1
            sudut = sisi * (1.25 - 0.62 * posisi + kelayuan * 0.35) * acak.uniform(0.95, 1.05)
            cabang = Node("Cabang", rot=sudut)
            node_sekarang.add(cabang)
            node_sekarang = cabang

        elif huruf == "L":
            posisi_daun = (ruas_ke - 1) / max(1, jumlah_ruas - 1)
            panjang = data_fase["panjang_daun_maks"] \
                * (.45 + .55 * math.sin(math.pi * min(1, .2 + .8 * posisi_daun) * .9)) \
                * (1 - .3 * posisi_daun)
            panjang *= (0.6 + 0.4 * vigor) * acak.uniform(0.93, 1.07)

            kuning_bawah = data_fase["kuning_bawah"]
            if kuning_bawah:
                kuning_alami = max(0.0, (kuning_bawah - daun_ke) / kuning_bawah)
            else:
                kuning_alami = 0.0
            kuning = clamp(0.55 * kondisi["stres_kering"] + 0.75 * kondisi["stres_basah"]
                           + kuning_alami * 0.85, 0, 1)

            lengkung = sisi * panjang * (.30 - .14 * posisi_daun + kelayuan * .15)
            node_sekarang.add(Daun(panjang, lengkung, kuning))
            daun_ke += 1

        elif huruf == "[":
            tumpukan.append((node_sekarang, sisi))
        elif huruf == "]":
            node_sekarang, sisi = tumpukan.pop()
        elif huruf == "M":
            ukuran_bunga = data_fase["bunga"] * (0.6 + 0.4 * vigor)
            node_sekarang.add(Bunga(ukuran_bunga, seed + 7))

    return akar_pohon
