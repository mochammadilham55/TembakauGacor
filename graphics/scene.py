class Node:
    def __init__(self, name, x=0.0, y=0.0, rot=0.0, sx=1.0, sy=1.0, tip=(0.0, 0.0)):
        self.name = name
        self.x, self.y = x, y
        self.rot = rot
        self.sx, self.sy = sx, sy
        self.tip = tip
        self.children = []

    def add(self, child):
        self.children.append(child)
        return child

    def draw(self, ctx):
        pass

    def render(self, ctx):
        ctx.save()
        ctx.translate(self.x, self.y)
        ctx.rotate(self.rot)
        ctx.scale(self.sx, self.sy)
        self.draw(ctx)
        if self.children:
            ctx.translate(*self.tip)
            for child in self.children:
                child.render(ctx)
        ctx.restore()

    def count(self):
        jumlah = 1
        for child in self.children:
            jumlah += child.count()
        return jumlah

    def to_dict(self, max_depth=4, _level=0):

        hasil = {"nama": self.name, "jumlah_node": self.count()}
        if _level < max_depth and self.children:
            kelompok = {}
            for child in self.children:
                kelompok.setdefault(child.name, []).append(child)
            hasil["anak"] = []
            for nama, anggota in kelompok.items():
                ringkasan = anggota[0].to_dict(max_depth, _level + 1)
                ringkasan["kali"] = len(anggota)
                hasil["anak"].append(ringkasan)
        return hasil
