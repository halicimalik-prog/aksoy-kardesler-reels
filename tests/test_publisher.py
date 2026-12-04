import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import publisher as p


class Sahte(p.Yayinci):
    def __init__(self, senaryo, token="IGQWxxx"):
        super().__init__("123", token)
        self.s = senaryo; self.log = []

    def _post(self, yol, **kw):
        self.log.append(("POST", yol, kw.get("video_url")))
        return self.s["post"](yol, kw)

    def _get(self, yol, **kw):
        self.log.append(("GET", yol))
        return self.s["get"](yol, kw)


class T(unittest.TestCase):
    def setUp(self):
        p.time.sleep = lambda *_: None

    def test_anahtar_turu(self):
        self.assertIn("graph.instagram.com", p.Yayinci("1", "IGAAB").taban)
        self.assertIn("graph.facebook.com", p.Yayinci("1", "EAAB").taban)
        with self.assertRaises(p.IGHata):
            p.Yayinci("1", "xyz")

    def test_hesap_kilidi(self):
        y = Sahte({"get": lambda y_, k: {"username": "Kardesler"}, "post": None})
        self.assertEqual(y.hesap_kilidi("@kardesler"), "kardesler")
        with self.assertRaises(p.IGHata):
            y.hesap_kilidi("baskasi")
        with self.assertRaises(p.IGHata):
            y.hesap_kilidi("")

    def test_basarili_paylasim(self):
        s = {"post": lambda y, k: {"id": "C1"} if y.endswith("/media") else {"id": "M1"},
             "get": lambda y, k: {"status_code": "FINISHED"} if y == "C1" else {"permalink": "https://ig/p/x"}}
        self.assertEqual(Sahte(s).paylas("u", "c"), ("M1", "https://ig/p/x"))

    def test_transcode_yeniden_dene(self):
        sayac = {"n": 0}
        def post(y, k):
            if y.endswith("/media"):
                sayac["n"] += 1
                return {"id": f"C{sayac['n']}"}
            return {"id": "M1"}
        def get(y, k):
            if y == "C1":
                return {"status_code": "ERROR", "status": "Error: Video Transcoding Error (2207082)"}
            if y == "C2":
                return {"status_code": "FINISHED"}
            return {"permalink": "pl"}
        urls = []
        y = Sahte({"post": post, "get": get})
        mid, _ = y.paylas("v1.mp4", "c", lambda n: urls.append(n) or "fix1.mp4")
        self.assertEqual((mid, urls), ("M1", [1]))
        self.assertEqual([l[2] for l in y.log if l[1].endswith("/media")], ["v1.mp4", "fix1.mp4"])

    def test_diger_hata_yeniden_denenmez(self):
        def get(y, k): return {"status_code": "ERROR", "status": "Error: baska sorun (2207001)"}
        y = Sahte({"post": lambda y, k: {"id": "C1"}, "get": get})
        with self.assertRaises(p.IGHata):
            y.paylas("v", "c", lambda n: "x")

    def test_publish_hatasi_ama_PUBLISHED(self):
        def post(y, k):
            if y.endswith("/media"): return {"id": "C1"}
            raise p.IGHata("zaman aşımı")
        def get(y, k): return {"status_code": "PUBLISHED"} if k.get("fields") == "status_code,status" else {"permalink": "pl"}
        y = Sahte({"post": post, "get": get})
        self.assertEqual(y.paylas("v", "c"), ("C1", "pl"))
        self.assertEqual(sum(1 for l in y.log if l[1].endswith("media_publish")), 1)  # tekrar denenmedi

    def test_publish_hatasi_yayinlanmadi(self):
        def post(y, k):
            if y.endswith("/media"): return {"id": "C1"}
            raise p.IGHata("hata")
        def get(y, k): return {"status_code": "FINISHED"}
        with self.assertRaises(p.IGHata):
            Sahte({"post": post, "get": get}).paylas("v", "c")

if __name__ == "__main__":
    unittest.main()
