import unittest

from app import app
from graphics.growth import fase_dari_umur
from graphics.renderer import bangun_scene

class TesApi(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_info_tetap_berjalan_walau_masukan_aneh(self):
        for query in ("fase=99&hujan=NaN", "fase=2&hujan=1200", "fase=0&hujan=100", "fase=abc&hujan=abc"):
            jawaban = self.client.get("/api/info?" + query)
            self.assertEqual(jawaban.status_code, 200)
            self.assertIn("kategori_simulasi", jawaban.json["kondisi"])

    def test_render_menghasilkan_png(self):
        jawaban = self.client.get("/render.png?fase=3&hujan=100")
        self.assertEqual(jawaban.status_code, 200)
        self.assertTrue(jawaban.data.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_render_bingkai_animasi_tumbuh(self):
        for tumbuh in ("0", "0.5", "1", "abc", "9"):
            jawaban = self.client.get("/render.png?fase=2&hujan=100&tumbuh=" + tumbuh)
            self.assertEqual(jawaban.status_code, 200)

    def test_umur_menentukan_fase(self):
        jawaban = self.client.get("/api/info?umur=80&hujan=100")
        self.assertEqual(jawaban.json["kondisi"]["fase"], 2)
        for umur in ("0", "40", "999", "abc"):
            self.assertEqual(self.client.get("/render.png?hujan=100&umur=" + umur).status_code, 200)

    def test_bulan_memakai_et0_bulan_itu(self):
        oktober = self.client.get("/api/info?umur=100&hujan=60&bulan=Oktober").json["kondisi"]
        manual = self.client.get("/api/info?umur=100&hujan=60&bulan=xyz").json["kondisi"]
        self.assertEqual(oktober["bulan"], "Oktober")
        self.assertEqual(oktober["hari_bulan"], 31)
        self.assertIsNone(manual["bulan"])
        self.assertEqual(manual["eto_mm_hari"], 2.52)
        self.assertEqual(self.client.get("/render.png?umur=100&hujan=60&bulan=Oktober").status_code, 200)

    def test_jumlah_daun_panel_sama_dengan_gambar(self):
        def hitung(node):
            return (node.name == "Daun") + sum(hitung(anak) for anak in node.children)
        for umur in (0, 20, 55, 80, 87, 100, 110):
            fase, tumbuh = fase_dari_umur(umur)
            kondisi = self.client.get("/api/info?hujan=150&umur=%d" % umur).json["kondisi"]
            lahan, _ = bangun_scene(fase, 150, 1, round(tumbuh, 2))
            self.assertEqual(kondisi["jumlah_daun"], hitung(lahan))

    def test_data_berisi_744_baris(self):
        jawaban = self.client.get("/api/data")
        self.assertEqual(jawaban.status_code, 200)
        self.assertEqual(len(jawaban.json), 744)

    def test_beranda_dan_simulasi(self):
        beranda = self.client.get("/")
        self.assertEqual(beranda.status_code, 200)
        self.assertIn(b'href="/simulasi"', beranda.data)
        self.assertIn(b"Brouwer", beranda.data)
        simulasi = self.client.get("/simulasi")
        self.assertEqual(simulasi.status_code, 200)
        self.assertIn(b'id="gambarA"', simulasi.data)

    def test_daftar_empat_fase(self):
        jawaban = self.client.get("/api/fase")
        self.assertEqual(len(jawaban.json), 4)
        self.assertEqual(len(jawaban.json[0]["kebutuhan_air_bulan"]), 12)

if __name__ == "__main__":
    unittest.main()
