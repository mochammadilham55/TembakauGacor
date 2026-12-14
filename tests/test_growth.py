import unittest

from graphics.growth import ETO_BULANAN, FASE, HARI_BULAN, KECAMBAH, daun_dipetik, fase_antara, fase_dari_umur, hitung_kondisi
from graphics.lsystem import ekspansi, ATURAN, string_tembakau

KC_FASE = (0.35, 0.35, 0.75, 0.90)
ET0_SEBULAN = 2.52 * 30

class TesModelAir(unittest.TestCase):
    def test_hujan_nol_membuat_stres_kering(self):
        for nomor in range(len(FASE)):
            hasil = hitung_kondisi(nomor, 0)
            self.assertEqual(hasil["stres_kering"], 1.0)
            self.assertEqual(hasil["stres_basah"], 0.0)
            self.assertEqual(hasil["indeks_kondisi"], 0)

    def test_hujan_cukup_membuat_kondisi_terbaik(self):
        for nomor in range(len(FASE)):
            hasil = hitung_kondisi(nomor, 150)
            self.assertEqual(hasil["indeks_kondisi"], 100)
            self.assertEqual(hasil["kategori_simulasi"], "Baik")

    def test_kebutuhan_air_mengikuti_kc_fao(self):
        for nomor, kc in enumerate(KC_FASE):
            kebutuhan = kc * ET0_SEBULAN
            setengah = hitung_kondisi(nomor, kebutuhan / 2)
            self.assertAlmostEqual(setengah["etc_skenario_mm"], kebutuhan)
            self.assertEqual(setengah["stres_kering"], 0.5)
            self.assertEqual(hitung_kondisi(nomor, kebutuhan)["indeks_kondisi"], 100)

    def test_et0_bulanan_dari_fitriani(self):
        self.assertEqual(len(ETO_BULANAN), 12)
        self.assertAlmostEqual(sum(ETO_BULANAN.values()) / 12, 2.52, places=2)
        self.assertEqual(sum(HARI_BULAN.values()), 365)
        oktober = hitung_kondisi(3, 0, "Oktober")
        self.assertEqual((oktober["eto_mm_hari"], oktober["hari_bulan"]), (2.47, 31))
        self.assertAlmostEqual(oktober["etc_skenario_mm"], round(0.90 * 2.47 * 31, 2))
        self.assertEqual(hitung_kondisi(2, 0, "Februari")["hari_bulan"], 28)

    def test_keterangan_umur_fase_tidak_tertimpa(self):
        for nomor, data_fase in enumerate(FASE):
            self.assertEqual(hitung_kondisi(nomor, 100, "Mei")["hari"], data_fase["hari"])

    def test_tanpa_bulan_memakai_et0_rata_rata(self):
        for bulan in (None, "", "Bulan13"):
            hasil = hitung_kondisi(3, 60, bulan)
            self.assertIsNone(hasil["bulan"])
            self.assertEqual((hasil["eto_mm_hari"], hasil["hari_bulan"]), (2.52, 30))

    def test_stres_basah_antara_180_dan_450_mm(self):
        for nomor in range(len(FASE)):
            self.assertEqual(hitung_kondisi(nomor, 180)["stres_basah"], 0.0)
            self.assertEqual(hitung_kondisi(nomor, 315)["stres_basah"], 0.5)
            self.assertEqual(hitung_kondisi(nomor, 450)["stres_basah"], 1.0)
            self.assertEqual(hitung_kondisi(nomor, 1200)["stres_basah"], 1.0)

    def test_masukan_di_luar_batas_dirapikan(self):
        self.assertEqual(hitung_kondisi(99, 100)["fase"], len(FASE) - 1)
        self.assertEqual(hitung_kondisi(-5, 100)["fase"], 0)

class TesLSystem(unittest.TestCase):
    def test_contoh_ekspansi(self):
        self.assertEqual(ekspansi("A", ATURAN, 1), "F[+L]F[-L]A")
        self.assertEqual(ekspansi("A", ATURAN, 2), "F[+L]F[-L]F[+L]F[-L]A")

    def test_jumlah_daun_sama_dengan_huruf_L(self):
        for nomor, data_fase in enumerate(FASE):
            string = string_tembakau(data_fase["jumlah_daun"])
            self.assertEqual(hitung_kondisi(nomor, 150)["jumlah_daun"], string.count("L"))

    def test_jumlah_daun_ganjil_dan_genap(self):
        for jumlah in range(0, 25):
            string = string_tembakau(jumlah)
            self.assertEqual(string.count("L"), jumlah)
            self.assertNotIn("A", string)
            self.assertEqual(string.count("["), string.count("]"))

class TesAnimasiTumbuh(unittest.TestCase):
    def test_ujung_animasi_sama_dengan_fase(self):
        for nomor in range(1, len(FASE)):
            self.assertEqual(fase_antara(nomor, 1), dict(FASE[nomor], daun_dipetik=daun_dipetik(nomor, 1)))
            self.assertEqual(fase_antara(nomor, 0)["tinggi_dasar"], FASE[nomor - 1]["tinggi_dasar"])
        self.assertEqual(fase_antara(0, 0)["jumlah_daun"], KECAMBAH["jumlah_daun"])

    def test_tanaman_makin_tinggi_dan_berdaun_saat_tumbuh(self):
        for nomor in range(len(FASE)):
            tinggi = [fase_antara(nomor, t / 10)["tinggi_dasar"] * fase_antara(nomor, t / 10)["skala"] for t in range(11)]
            daun = [fase_antara(nomor, t / 10)["jumlah_daun"] for t in range(11)]
            self.assertEqual(tinggi, sorted(tinggi))
            self.assertEqual(daun, sorted(daun))


class TesUmurTanaman(unittest.TestCase):
    def test_umur_menjadi_fase_dan_tumbuh(self):
        self.assertEqual(fase_dari_umur(0), (0, 0.0))
        self.assertEqual(fase_dari_umur(40), (0, 1.0))
        self.assertEqual(fase_dari_umur(70), (1, 1.0))
        self.assertEqual(fase_dari_umur(80), (2, (80 - 70) / 17))
        self.assertEqual(fase_dari_umur(110), (3, 1.0))

    def test_rentang_umur_fase_bersambung(self):
        for nomor in range(1, len(FASE)):
            self.assertEqual(FASE[nomor]["umur"][0], FASE[nomor - 1]["umur"][1])

if __name__ == "__main__":
    unittest.main()


class TesPemetikan(unittest.TestCase):
    def test_hanya_fase_panen_yang_dipetik(self):
        for nomor in range(len(FASE) - 1):
            for t in range(11):
                self.assertEqual(fase_antara(nomor, t / 10)["daun_dipetik"], 0)

    def test_daun_dipetik_bertahap_dari_bawah(self):
        dipetik = [fase_antara(3, t / 10)["daun_dipetik"] for t in range(11)]
        self.assertEqual(dipetik, [3 * k for k in range(11)])
        self.assertEqual(FASE[3]["jumlah_daun"] - dipetik[-1], 6)

    def test_daun_tersisa_menurut_umur(self):
        for umur, tersisa in ((87, 36), (100, 21), (110, 6)):
            fase, tumbuh = fase_dari_umur(umur)
            data_fase = fase_antara(fase, tumbuh)
            self.assertEqual(data_fase["jumlah_daun"] - data_fase["daun_dipetik"], tersisa)
