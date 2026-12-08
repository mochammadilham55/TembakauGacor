import math
import random

import cairo

from .scene import Node
from .util import clamp, mix, rgb255

W = 960
H = 640
GY = 430
CX = W // 2

class Langit(Node):

    def __init__(self, hujan, seed):
        super().__init__("Langit")
        self.seed = seed
        self.awan = clamp(hujan / 400.0, 0, 1)
        self.panas = clamp((70 - hujan) / 70.0, 0, 1)

    def draw(self, ctx):
        acak = random.Random(self.seed + 11)

        warna_atas = mix(rgb255(92, 168, 232), rgb255(98, 108, 120), self.awan * 0.9)
        warna_bawah = mix(rgb255(206, 234, 249), rgb255(170, 178, 186), self.awan * 0.9)
        warna_bawah = mix(warna_bawah, rgb255(250, 226, 170), self.panas * 0.5 * (1 - self.awan))
        gradien = cairo.LinearGradient(0, 0, 0, GY)
        gradien.add_color_stop_rgb(0, *warna_atas)
        gradien.add_color_stop_rgb(1, *warna_bawah)
        ctx.rectangle(0, 0, W, GY + 4)
        ctx.set_source(gradien)
        ctx.fill()

        terang = 0.95 * (1 - 0.85 * self.awan)
        warna_matahari = mix(rgb255(255, 248, 210), rgb255(255, 190, 90), self.panas)
        matahari = cairo.RadialGradient(830, 80, 6, 830, 80, 170)
        matahari.add_color_stop_rgba(0, *warna_matahari, terang)
        matahari.add_color_stop_rgba(0.25, *warna_matahari, terang * 0.45)
        matahari.add_color_stop_rgba(1, *warna_matahari, 0)
        ctx.set_source(matahari)
        ctx.arc(830, 80, 170, 0, 2 * math.pi)
        ctx.fill()

        warna_awan = mix(rgb255(255, 255, 255), rgb255(120, 128, 138), self.awan)
        jumlah_awan = 2 + int(6 * self.awan)
        for _ in range(jumlah_awan):
            pusat_x = acak.uniform(-30, W + 30)
            pusat_y = acak.uniform(25, GY - 190)
            s = acak.uniform(0.7, 1.4) * (0.8 + 0.6 * self.awan)

            ctx.push_group()
            for _ in range(7):
                x = pusat_x + acak.uniform(-60, 60) * s
                y = pusat_y + acak.uniform(-12, 12) * s
                r = acak.uniform(18, 36) * s
                ctx.arc(x, y, r, 0, 2 * math.pi)
                ctx.set_source_rgb(*warna_awan)
                ctx.fill()
            ctx.pop_group_to_source()

            topeng = cairo.LinearGradient(0, pusat_y - 38 * s, 0, pusat_y + 38 * s)
            topeng.add_color_stop_rgba(0, 0, 0, 0, 0.95)
            topeng.add_color_stop_rgba(1, 0, 0, 0, 0.25)
            ctx.mask(topeng)

        frekuensi = [acak.uniform(0.004, 0.011) for _ in range(3)]
        geser_fase = [acak.uniform(0, 6.28) for _ in range(3)]
        bukit = [
            (rgb255(124, 178, 150), 60, 30),
            (rgb255(96, 158, 100), 34, 12),
        ]
        for i, (warna, tinggi, jarak) in enumerate(bukit):
            ctx.move_to(0, GY + 4)
            for x in range(0, W + 8, 8):
                y = GY - jarak \
                    - tinggi * (0.5 + 0.5 * math.sin(frekuensi[i] * x * (1 + i) + geser_fase[i])) \
                    - 5 * math.sin(frekuensi[2] * 3 * x + geser_fase[2])
                ctx.line_to(x, y)
            ctx.line_to(W, GY + 4)
            ctx.close_path()
            ctx.set_source_rgba(*mix(warna, rgb255(160, 170, 175), self.awan * 0.5), 0.96)
            ctx.fill()

        rumput = cairo.LinearGradient(0, GY - 16, 0, GY + 6)
        rumput.add_color_stop_rgb(0, *rgb255(120, 172, 84))
        rumput.add_color_stop_rgb(1, *rgb255(70, 110, 50))
        ctx.rectangle(0, GY - 12, W, 20)
        ctx.set_source(rumput)
        ctx.fill()

class Tanah(Node):

    def __init__(self, hujan, seed):
        super().__init__("Tanah")
        self.hujan = hujan
        self.seed = seed

    def draw(self, ctx):
        acak = random.Random(self.seed + 23)
        kering = clamp((70 - self.hujan) / 70.0, 0, 1)
        basah = clamp(self.hujan / 300.0, 0, 1)

        lapisan = [
            (GY + 6, GY + 90, rgb255(88, 62, 40)),
            (GY + 90, GY + 150, rgb255(124, 90, 58)),
            (GY + 150, H, rgb255(158, 122, 82)),
        ]
        for atas, bawah, warna in lapisan:
            warna = mix(mix(warna, rgb255(200, 170, 120), kering * 0.45), (0, 0, 0), basah * 0.18)
            ctx.rectangle(0, atas, W, bawah - atas)
            ctx.set_source_rgb(*warna)
            ctx.fill()
            for _ in range(110):
                x = acak.uniform(0, W)
                y = acak.uniform(atas, bawah)
                r = acak.uniform(.8, 2.3)
                ctx.arc(x, y, r, 0, 2 * math.pi)
                if acak.random() < .5:
                    ctx.set_source_rgba(0, 0, 0, .13)
                else:
                    ctx.set_source_rgba(1, 1, 1, .07)
                ctx.fill()

        if kering > 0.05:
            ctx.save()
            ctx.rectangle(0, GY + 6, W, 150)
            ctx.clip()
            ctx.set_source_rgba(0.08, 0.05, 0.03, 0.55 * kering)
            ctx.set_line_width(1.6)
            jumlah_retakan = int(8 + 18 * kering)
            for _ in range(jumlah_retakan):
                x = acak.uniform(0, W)
                y = GY + 8
                sudut = acak.uniform(1.0, 2.1)
                ctx.move_to(x, y)
                for _ in range(acak.randint(4, 9)):
                    sudut += acak.uniform(-0.5, 0.5)
                    x += math.cos(sudut) * 11
                    y += abs(math.sin(sudut)) * 11
                    ctx.line_to(x, y)
                ctx.stroke()
            ctx.restore()

        genangan = clamp((self.hujan - 450) / 300, 0, 1)
        if genangan > 0:
            ctx.set_source_rgba(.30, .55, .75, .65 * genangan)
            ctx.rectangle(0, GY + 2, W, 8)
            ctx.fill()

        warna_basah = cairo.LinearGradient(0, GY + 6, 0, GY + 170)
        warna_basah.add_color_stop_rgba(0, 0.25, 0.5, 0.85, 0.5 * basah)
        warna_basah.add_color_stop_rgba(1, 0.25, 0.5, 0.85, 0)
        ctx.rectangle(0, GY + 6, W, 164)
        ctx.set_source(warna_basah)
        ctx.fill()

class Akar(Node):

    def __init__(self, besar, vigor, seed):
        super().__init__("Akar", x=CX, y=GY + 8)
        self.besar = besar
        self.vigor = vigor
        self.seed = seed

    def _cabang(self, ctx, acak, x, y, sudut, panjang, lebar, kedalaman):

        if kedalaman == 0 or panjang < 5:
            return
        jumlah_potongan = 4
        px, py = x, y
        for i in range(jumlah_potongan):
            sudut += acak.uniform(-.3, .3) + (math.pi / 2 - sudut) * .08
            nx = px + math.cos(sudut) * panjang / jumlah_potongan
            ny = py + math.sin(sudut) * panjang / jumlah_potongan
            if ny > H - 8 - (GY + 8) or abs(nx) > W / 2 - 8:
                return
            ctx.set_line_width(max(.7, lebar * (1 - i / (jumlah_potongan * 1.6))))
            ctx.set_source_rgba(.93, .85, .68, .95)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(px, py)
            ctx.line_to(nx, ny)
            ctx.stroke()
            if i >= 1 and acak.random() < .7:
                arah = acak.choice((-1, 1))
                sudut_cabang = sudut + arah * acak.uniform(.5, 1.0)
                self._cabang(ctx, acak, nx, ny, sudut_cabang, panjang * .55, lebar * .6, kedalaman - 1)
            px, py = nx, ny

    def draw(self, ctx):
        acak = random.Random(self.seed + 31)
        ukuran = self.besar * (0.6 + 0.4 * self.vigor)
        self._cabang(ctx, acak, 0, 0, math.pi / 2, 110 * ukuran + 24, 4.2 * ukuran + 1.2, 4)
        for _ in range(int(3 + 8 * ukuran)):
            x = acak.uniform(-8, 8)
            sudut = math.pi / 2 + acak.choice((-1, 1)) * acak.uniform(.9, 1.35)
            self._cabang(ctx, acak, x, 2, sudut, 60 * ukuran + 18, 2.4 * ukuran + .8, 4)

class Cuaca(Node):

    def __init__(self, stres, hujan, seed):
        super().__init__("Cuaca")
        self.stres = stres
        self.hujan = hujan
        self.seed = seed

    def draw(self, ctx):
        acak = random.Random(self.seed + 37)

        lebat = clamp((self.hujan - 240) / 260.0, 0, 1)
        if lebat > 0:
            ctx.set_source_rgba(0.85, 0.9, 0.97, 0.35 + 0.3 * lebat)
            ctx.set_line_width(1.1)
            for _ in range(int(120 + 650 * lebat)):
                x = acak.uniform(-40, W)
                y = acak.uniform(-20, GY + 4)
                panjang = acak.uniform(10, 24)
                ctx.move_to(x, y)
                ctx.line_to(x - panjang * .25, y + panjang)
            ctx.stroke()

        if self.stres > 0.02:
            ctx.save()
            ctx.set_operator(cairo.OPERATOR_MULTIPLY)
            ctx.set_source_rgba(0.95, 0.82, 0.55, clamp(self.stres * 0.45, 0, 0.45))
            ctx.rectangle(0, 0, W, GY + 6)
            ctx.fill()
            ctx.restore()

        vignette = cairo.RadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, W * 0.7)
        vignette.add_color_stop_rgba(0, 0, 0, 0, 0)
        vignette.add_color_stop_rgba(1, 0, 0, 0, 0.3)
        ctx.rectangle(0, 0, W, H)
        ctx.set_source(vignette)
        ctx.fill()
