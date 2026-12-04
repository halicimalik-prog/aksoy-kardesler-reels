import sys, unittest
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import saat_kapisi as sk

def t(s): return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=sk.TZ)

class Kapi(unittest.TestCase):
    S1 = ["17:45"]
    S3 = ["11:20", "17:35", "21:20"]

    def test_vakit_oncesi(self):
        self.assertFalse(sk.karar(t("2026-12-05 17:44"), self.S1, [])[0])

    def test_vakit_geldi(self):
        self.assertEqual(sk.karar(t("2026-12-05 17:50"), self.S1, [])[:2], (True, "17:45"))

    def test_zaten_paylasildi(self):
        k = [{"tarih": "2026-12-05", "slot": "17:45"}]
        self.assertFalse(sk.karar(t("2026-12-05 17:50"), self.S1, k)[0])

    def test_dunku_kayit_bugunu_engellemez(self):
        k = [{"tarih": "2026-12-04", "slot": "17:45"}]
        self.assertTrue(sk.karar(t("2026-12-05 17:50"), self.S1, k)[0])

    def test_zorla_kayit_vakti_doldurmaz(self):
        k = [{"tarih": "2026-12-05", "slot": ""}]
        self.assertTrue(sk.karar(t("2026-12-05 17:50"), self.S1, k)[0])

    def test_180dk_sinir(self):
        self.assertTrue(sk.karar(t("2026-12-05 20:45"), self.S1, [])[0])
        self.assertFalse(sk.karar(t("2026-12-05 20:46"), self.S1, [])[0])

    def test_gun_sonu_siniri(self):
        self.assertFalse(sk.karar(t("2026-12-05 23:31"), ["21:00"], [])[0])

    def test_kacirilan_telafi_edilmez(self):
        # 11:20 kaçırıldı, 17:35 vakti geldi -> yalnızca 17:35 için karar verilir
        p, slot, _ = sk.karar(t("2026-12-05 17:40"), self.S3, [])
        self.assertEqual((p, slot), (True, "17:35"))
        # 11:20 kaydı yok ama 17:35 geçti ve 21:20'ye gelindi -> 11:20 asla telafi edilmez
        p, slot, _ = sk.karar(t("2026-12-05 21:25"), self.S3, [{"tarih": "2026-12-05", "slot": "17:35"}])
        self.assertEqual(slot, "21:20")

    def test_sonraki_vakte_gelince_eski_kapanir(self):
        p, slot, _ = sk.karar(t("2026-12-05 21:25"), ["20:00", "21:20"], [])
        self.assertEqual((p, slot), (True, "21:20"))

    def test_slot_dosyasi(self):
        self.assertEqual(sk.slotlari_oku(), ["17:45"])

if __name__ == "__main__":
    unittest.main()
