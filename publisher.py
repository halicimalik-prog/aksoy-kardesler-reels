#!/usr/bin/env python3
"""Instagram Reels yayıncısı (resmî Meta Graph API). Yalnızca standart kütüphane.

Anahtar türü:
  IG...  -> Instagram ile giriş  (graph.instagram.com)
  EAA... -> Facebook ile giriş   (graph.facebook.com)
Video her iki yolda da herkese açık bir URL'den alınır (GitHub Release indirme adresi).

CLI:
  python publisher.py test      # hesabı ve yayın kotasını kontrol eder, paylaşım YAPMAZ
  python publisher.py yenile    # IG... uzun ömürlü anahtarı yeniler, yenisini stdout'a yazar
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_SURUM = os.environ.get("IG_API_VERSION", "v21.0")
TRANSCODE_KOD = "2207082"


class IGHata(Exception):
    def __init__(self, mesaj, kod=None, ham=None):
        super().__init__(mesaj)
        self.kod = str(kod) if kod is not None else None
        self.ham = ham

    def transcode_mu(self):
        m = str(self).lower()
        return self.kod == TRANSCODE_KOD or TRANSCODE_KOD in m or "transcod" in m


def _http(yontem, url, params=None, deneme=1, zaman_asimi=90):
    veri = None
    if params:
        kod = urllib.parse.urlencode(params)
        if yontem == "GET":
            url = f"{url}?{kod}"
        else:
            veri = kod.encode()
    son = None
    for i in range(deneme):
        try:
            istek = urllib.request.Request(url, data=veri, method=yontem)
            with urllib.request.urlopen(istek, timeout=zaman_asimi) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            govde = e.read().decode(errors="replace")
            try:
                hata = json.loads(govde).get("error", {})
            except Exception:
                hata = {}
            son = IGHata(
                hata.get("message") or f"HTTP {e.code}: {govde[:300]}",
                hata.get("error_subcode") or hata.get("code"),
                govde,
            )
            if e.code < 500:
                raise son
        except (urllib.error.URLError, TimeoutError) as e:
            son = IGHata(f"ağ hatası: {e}")
        time.sleep(3 * (i + 1))
    raise son


class Yayinci:
    def __init__(self, user_id, token):
        self.uid = str(user_id).strip()
        self.token = token.strip()
        if self.token.startswith("IG"):
            self.tur, host = "instagram", "graph.instagram.com"
        elif self.token.startswith("EAA"):
            self.tur, host = "facebook", "graph.facebook.com"
        else:
            raise IGHata("IG_ACCESS_TOKEN 'IG' ya da 'EAA' ile başlamalı")
        self.taban = f"https://{host}/{API_SURUM}"

    def _get(self, yol, **p):
        p["access_token"] = self.token
        return _http("GET", f"{self.taban}/{yol}", p, deneme=3)

    def _post(self, yol, **p):
        p["access_token"] = self.token
        return _http("POST", f"{self.taban}/{yol}", p, deneme=1)

    # --- hesap ---
    def kullanici_adi(self):
        return self._get(self.uid, fields="username").get("username", "")

    def hesap_kilidi(self, beklenen):
        gercek = self.kullanici_adi().lower().lstrip("@")
        if not beklenen or gercek != beklenen.strip().lower().lstrip("@"):
            raise IGHata(f"HESAP KİLİDİ: IG_USER_ID '{gercek}' hesabına ait, beklenen '{beklenen}'. Paylaşım durduruldu.")
        return gercek

    def kota(self):
        return self._get(f"{self.uid}/content_publishing_limit", fields="quota_usage,config")

    # --- paylaşım ---
    def konteyner(self, video_url, caption):
        return self._post(f"{self.uid}/media", media_type="REELS", video_url=video_url,
                          caption=caption, share_to_feed="true")["id"]

    def durum(self, cid):
        return self._get(cid, fields="status_code,status")

    def bekle(self, cid, en_cok_sn=900, aralik=10):
        bitis = time.time() + en_cok_sn
        while time.time() < bitis:
            d = self.durum(cid)
            kod = d.get("status_code")
            if kod in ("FINISHED", "PUBLISHED"):
                return kod
            if kod in ("ERROR", "EXPIRED"):
                durum_metni = d.get("status", "") or kod
                m = re.search(r"\b(22\d{5})\b", durum_metni)
                raise IGHata(f"kapsayıcı {kod}: {durum_metni}", m.group(1) if m else None, json.dumps(d))
            time.sleep(aralik)
        raise IGHata("kapsayıcı zaman aşımına uğradı (FINISHED olmadı)")

    def yayinla_konteyner(self, cid):
        return self._post(f"{self.uid}/media_publish", creation_id=cid)["id"]

    def permalink(self, media_id):
        try:
            return self._get(media_id, fields="permalink").get("permalink", "")
        except IGHata:
            return ""

    def paylas(self, video_url, caption, yeniden_kodla=None, en_cok_deneme=4):
        """Reel yükler ve yayınlar. Dönüş: (media_id, permalink).

        - Transcoding hatasında (2207082) yeniden_kodla(n) -> yeni URL ile yeni kapsayıcı açar.
        - media_publish hata verse bile kapsayıcı PUBLISHED ise paylaşım yapılmış sayılır.
        - media_publish aşaması ASLA tekrar denenmez (çift paylaşım olmasın).
        """
        url = video_url
        cid = None
        for n in range(1, en_cok_deneme + 1):
            try:
                cid = self.konteyner(url, caption)
                self.bekle(cid)
                break
            except IGHata as e:
                print(f"[deneme {n}/{en_cok_deneme}] {e}", file=sys.stderr)
                if e.transcode_mu() and yeniden_kodla and n < en_cok_deneme:
                    url = yeniden_kodla(n)
                    continue
                raise
        try:
            mid = self.yayinla_konteyner(cid)
        except Exception as e:  # noqa: BLE001
            print(f"media_publish hata verdi: {e}; kapsayıcı durumuna bakılıyor", file=sys.stderr)
            time.sleep(10)
            try:
                kod = self.durum(cid).get("status_code")
            except Exception:  # noqa: BLE001
                kod = None
            if kod == "PUBLISHED":
                mid = cid
            else:
                if isinstance(e, IGHata):
                    e.asama = "publish"
                raise
        return mid, self.permalink(mid)


def yenile(token):
    if not token.startswith("IG"):
        raise IGHata("Yenileme yalnızca IG... anahtarı içindir (EAA anahtarı için Meta panelinden yenile)")
    r = _http("GET", "https://graph.instagram.com/refresh_access_token",
              {"grant_type": "ig_refresh_token", "access_token": token}, deneme=3)
    return r["access_token"], r.get("expires_in")


def ortamdan():
    eksik = [k for k in ("IG_USER_ID", "IG_ACCESS_TOKEN") if not os.environ.get(k)]
    if eksik:
        raise IGHata("Eksik secret: " + ", ".join(eksik))
    return Yayinci(os.environ["IG_USER_ID"], os.environ["IG_ACCESS_TOKEN"])


def main(argv):
    komut = argv[1] if len(argv) > 1 else "test"
    try:
        if komut == "test":
            y = ortamdan()
            ad = y.hesap_kilidi(os.environ.get("IG_USERNAME", ""))
            print(f"OK hesap: @{ad} | giriş türü: {y.tur} | API {API_SURUM}")
            print("Yayın kotası:", json.dumps(y.kota(), ensure_ascii=False))
            print("Bağlantı testi başarılı. Paylaşım yapılmadı.")
        elif komut == "yenile":
            yeni, sn = yenile(os.environ["IG_ACCESS_TOKEN"])
            print(f"::add-mask::{yeni}")
            print(yeni)
            print(f"yeni anahtar {sn} sn geçerli", file=sys.stderr)
        else:
            print("kullanım: publisher.py test|yenile")
            return 2
    except IGHata as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
