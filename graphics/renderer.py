import io
from functools import lru_cache

import cairo

from .growth import fase_antara, hitung_kondisi
from .lingkungan import CX, GY, H, W, Akar, Cuaca, Langit, Tanah
from .scene import Node
from .tanaman import bangun_tanaman

class Polibag(Node):

    def __init__(self):
        super().__init__("Polibag", x=CX, y=GY + 2)

    def draw(self, ctx):
        ctx.rectangle(-34, -6, 68, 22)
        ctx.set_source_rgb(0.27, 0.27, 0.3)
        ctx.fill()

def bangun_scene(fase, hujan, seed, tumbuh=1.0, bulan=None):

    kondisi = hitung_kondisi(fase, hujan, bulan)
    data_fase = fase_antara(kondisi["fase"], tumbuh)
    kondisi["jumlah_daun"] = data_fase["jumlah_daun"] - data_fase["daun_dipetik"]
    kondisi["daun_dipetik"] = data_fase["daun_dipetik"]

    lahan = Node("Lahan")
    lahan.add(Langit(hujan, seed))
    lahan.add(Tanah(hujan, seed))
    lahan.add(Akar(data_fase["akar"], kondisi["vigor"], seed))

    tanaman = bangun_tanaman(kondisi, data_fase, seed)
    tanaman.x, tanaman.y = CX, GY + 8

    if kondisi["fase"] == 0:
        lahan.add(Polibag())
    lahan.add(tanaman)
    lahan.add(Cuaca(kondisi["stres"], hujan, seed))
    return lahan, kondisi

@lru_cache(maxsize=64)
def render_png(fase, hujan, seed=1, tumbuh=1.0, bulan=None):
    lahan, _ = bangun_scene(fase, hujan, seed, tumbuh, bulan)
    permukaan = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(permukaan)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    lahan.render(ctx)
    buffer = io.BytesIO()
    permukaan.write_to_png(buffer)
    return buffer.getvalue()

def info_scene(fase, hujan, seed=1, tumbuh=1.0, bulan=None):
    lahan, kondisi = bangun_scene(fase, hujan, seed, tumbuh, bulan)
    return kondisi, lahan.count(), lahan.to_dict(max_depth=32)
