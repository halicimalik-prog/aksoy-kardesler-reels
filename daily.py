#!/usr/bin/env python3
"""Günlük akış yöneticisi.

  dogrula                 bölüm dosyalarını ve araçları kontrol eder
  status                  kuyruk / hazır stok durumunu yazar
  pick-prepare            hazırlanacak sıradaki bölümü seçer (GITHUB_OUTPUT: hazirla, id, devam)
  build <id>              kaynak videoyu (videos/<id>.mp4, bölümdeki video_url ya da 'kaynak-<id>' Release) Reels biçimine getirir, 'hazir-<id>' Release'ine yükler
  caption <id>            açıklama metnini yazdırır
  prompt <id>             Higgsfield sahne promptlarını (karakter kartlarıyla) yazdırır
  publish --slot HH:MM    sıradaki hazır videoyu Instagram'a Reel olarak paylaşır, state/posted.json'a yazar
  temizle <id>            paylaşılan bölümün hazır Release'ini siler
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import saat_kapisi
from engine import video as vid

KOK = Path(__file__).resolve().parent
EP_DIR = KOK / "episodes"
POSTED = KOK / "state" / "posted.json"
WORK = KOK / "work"
HEDEF_STOK = 3
GEREKLI = ("id", "title", "caption", "hashtags", "sahneler")
YZ_NOTU = "Bu video yapay zekâ ile üretilmiştir. Kurgusal bir hikâyedir; yatırım tavsiyesi değildir."


# ---------- yardımcılar ----------
def gh(*a, check=False):
    r = subprocess.run(["gh", *a], capture_output=True, text=True, cwd=KOK)
    if check and r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(a[:3])} hata: {r.stderr.strip()}")
    return r


def repo_adi():
    r = os.environ.get("GITHUB_REPOSITORY")
    if r:
        return r
    return gh("repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner", check=True).stdout.strip()


def cikti(**kw):
    yol = os.environ.get("GITHUB_OUTPUT")
    satirlar = "".join(f"{k}={v}\n" for k, v in kw.items())
    if yol:
        with open(yol, "a", encoding="utf-8") as f:
            f.write(satirlar)
    print(" ".join(f"{k}={v}" for k, v in kw.items()))


def bolumler():
    out = []
    for yol in sorted(EP_DIR.glob("*.json")):
        b = json.loads(yol.read_text(encoding="utf-8"))
        b["_dosya"] = yol.name
        out.append(b)
    return out


def kayitlar():
    return saat_kapisi.kayitlari_oku(POSTED)


def kayit_yaz(liste):
    POSTED.parent.mkdir(parents=True, exist_ok=True)
    POSTED.write_text(json.dumps(liste, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def kuyruk():
    yapilan = {k["id"] for k in kayitlar()}
    return [b for b in bolumler() if b["id"] not in yapilan]


def release(tag):
    r = gh("release", "view", tag, "--json", "body,assets")
    return json.loads(r.stdout) if r.returncode == 0 else None


def hazir_mi(bid):
    r = release(f"hazir-{bid}")
    return bool(r) and not (r.get("body") or "").startswith("paylasildi") and any(
        a["name"] == "video.mp4" for a in r.get("assets", []))


def bolum(bid):
    return next((b for b in bolumler() if b["id"] == bid), {})


def kaynak_var_mi(bid):
    if (KOK / "videos" / f"{bid}.mp4").exists() or bolum(bid).get("video_url"):
        return True
    r = release(f"kaynak-{bid}")
    return bool(r) and any(a["name"].lower().endswith(".mp4") for a in r.get("assets", []))


def aciklama(b):
    govde = b["caption"].strip()
    etiketler = " ".join(h if h.startswith("#") else f"#{h}" for h in b["hashtags"][:30])
    metin = f"{govde}\n\n{etiketler}\n\n{YZ_NOTU}"
    return metin[:2200]


# ---------- komutlar ----------
def k_dogrula(_):
    hata = []
    idler = set()
    for b in bolumler():
        ad = b["_dosya"]
        for alan in GEREKLI:
            if not b.get(alan):
                hata.append(f"{ad}: '{alan}' eksik")
        if b.get("id") in idler:
            hata.append(f"{ad}: id tekrar ediyor")
        idler.add(b.get("id"))
        if not str(ad).startswith(f"{b.get('id')}_"):
            hata.append(f"{ad}: dosya adı '{b.get('id')}_...' ile başlamalı")
        if len(b.get("hashtags", [])) > 30:
            hata.append(f"{ad}: 30'dan fazla etiket")
        if len(f"{b.get('caption', '')}\n\n{' '.join(b.get('hashtags', []))}\n\n{YZ_NOTU}") > 2200:
            hata.append(f"{ad}: açıklama 2200 karakteri aşıyor")
    sirali = sorted(bolumler(), key=lambda x: x.get("no", 0))
    for onceki, sonraki in zip(sirali, sirali[1:]):
        if "kasa_sonra" in onceki and "kasa_once" in sonraki and onceki["kasa_sonra"] != sonraki["kasa_once"]:
            hata.append(f"kasa zinciri kopuk: {onceki['id']} sonrası {onceki['kasa_sonra']} != {sonraki['id']} öncesi {sonraki['kasa_once']}")
    for arac in ("ffmpeg", "ffprobe", "gh"):
        if not shutil.which(arac):
            hata.append(f"araç yok: {arac}")
    if not saat_kapisi.slotlari_oku():
        hata.append("kanal/slotlar.txt boş")
    print(f"{len(idler)} bölüm kontrol edildi, slotlar: {saat_kapisi.slotlari_oku()}")
    if hata:
        print("HATALAR:\n- " + "\n- ".join(hata))
        return 1
    print("Doğrulama tamam.")
    return 0


def k_status(_):
    q = kuyruk()
    hazir = [b["id"] for b in q if hazir_mi(b["id"])]
    print(f"toplam bölüm: {len(bolumler())} | paylaşılan: {len(kayitlar())} | kuyrukta: {len(q)}")
    print(f"hazır stok: {len(hazir)} {hazir} (hedef {HEDEF_STOK})")
    print(f"yayında bayrağı (assets/yayinda): {'VAR' if saat_kapisi.yayinda_mi() else 'YOK, robot paylaşmaz'}")
    cikti(kuyruk=len(q), stok=len(hazir))
    return 0


def k_pick_prepare(_):
    q = kuyruk()
    hazir = [b for b in q if hazir_mi(b["id"])]
    if len(hazir) >= HEDEF_STOK:
        print(f"Stok yeterli ({len(hazir)}).")
        cikti(hazirla="false", id="", devam="false")
        return 0
    for b in q:
        if b in hazir:
            continue
        if kaynak_var_mi(b["id"]):
            cikti(hazirla="true", id=b["id"], devam="true" if len(hazir) + 1 < HEDEF_STOK else "false")
            return 0
        print(f"Bölüm {b['id']} için kaynak video yok: videos/{b['id']}.mp4 yükle ya da 'kaynak-{b['id']}' Release'i aç.")
        break  # sıra bozulmasın: sıradaki bölümün videosu gelmeden sonrakini hazırlama
    cikti(hazirla="false", id="", devam="false")
    return 0


def k_build(a):
    bid = a.id
    WORK.mkdir(exist_ok=True)
    kaynak = KOK / "videos" / f"{bid}.mp4"
    url = bolum(bid).get("video_url")
    if not kaynak.exists() and url:
        kaynak = WORK / "kaynak.mp4"
        r = subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(kaynak), url])
        if r.returncode != 0:
            raise RuntimeError(f"video indirilemedi: {url}")
    if not kaynak.exists():
        gh("release", "download", f"kaynak-{bid}", "--pattern", "*.mp4", "--dir", str(WORK / "kaynak"), "--clobber", check=True)
        bulunan = sorted((WORK / "kaynak").glob("*.mp4"))
        if not bulunan:
            raise RuntimeError("kaynak Release'inde .mp4 yok")
        kaynak = bulunan[0]
    cikis = WORK / "video.mp4"
    print("kaynak:", vid.bilgi(kaynak))
    print("hazır :", vid.hazirla(kaynak, cikis))
    tag = f"hazir-{bid}"
    if release(tag):
        gh("release", "delete", tag, "--cleanup-tag", "--yes")
    gh("release", "create", tag, str(cikis), "--title", f"Hazır video {bid}", "--notes", "hazir", "--latest=false", check=True)
    print(f"{tag} yüklendi.")
    return 0


def k_caption(a):
    b = next(x for x in bolumler() if x["id"] == a.id)
    print(aciklama(b))
    return 0


def k_prompt(a):
    """Higgsfield'a yapıştırılacak sahne promptlarını yazdırır (karakter kartları otomatik eklenir)."""
    kart = json.loads((KOK / "kanal" / "karakterler.json").read_text(encoding="utf-8"))
    b = next(x for x in bolumler() if x["id"] == a.id)
    print(f"=== Bölüm {b['id']}: {b['title']} ===")
    for s in b["sahneler"]:
        kim = {k for k, _ in s["diyalog"]} | {n for n in kart["karakterler"] if n in s["gorsel_prompt"]}
        kartlar = " ".join(kart["karakterler"][n] + "." for n in kart["karakterler"] if n in kim)
        diyalog = " ".join(f'{k} says in Turkish: "{t}"' for k, t in s["diyalog"])
        print(f"\n--- Sahne {s['n']} (~{s['sure_sn']} sn) ---")
        print(f"{s['gorsel_prompt']}. {kartlar} {diyalog}")
        if s.get("ekran_yazisi"):
            print(f"[Kurguda ekrana yaz: {s['ekran_yazisi']}]")
    print("\nAçıklama:\n" + aciklama(b))
    return 0


def onar():
    """Paylaşım yapılmış ama posted.json'a yazılamamışsa (push hatası) kaydı Release notundan geri yükler."""
    r = gh("release", "list", "--limit", "100", "--json", "tagName")
    if r.returncode != 0:
        return
    liste = kayitlar()
    var = {k["id"] for k in liste}
    degisti = False
    for t in json.loads(r.stdout):
        tag = t["tagName"]
        if not tag.startswith("hazir-"):
            continue
        bid = tag[len("hazir-"):]
        info = release(tag)
        govde = (info or {}).get("body") or ""
        if govde.startswith("paylasildi") and bid not in var:
            try:
                liste.append(json.loads(govde[len("paylasildi"):].strip()))
                degisti = True
                print(f"kayıt onarıldı: {bid}")
            except ValueError:
                pass
    if degisti:
        kayit_yaz(sorted(liste, key=lambda k: (k["tarih"], k.get("saat", ""))))


def k_publish(a):
    if not saat_kapisi.yayinda_mi():
        print("assets/yayinda yok: paylaşım yapılmadı.")
        return 0
    import publisher

    onar()
    sec = next((b for b in kuyruk() if hazir_mi(b["id"])), None)
    if not sec:
        print("Hazır video yok! Hazırla iş akışı çalıştırılacak.")
        return 3
    bid = sec["id"]
    y = publisher.ortamdan()
    print("hesap kilidi:", y.hesap_kilidi(os.environ.get("IG_USERNAME", "")))
    taban = f"https://github.com/{repo_adi()}/releases/download/hazir-{bid}"

    def yeniden_kodla(n):
        WORK.mkdir(exist_ok=True)
        gh("release", "download", f"hazir-{bid}", "--pattern", "video.mp4", "--dir", str(WORK), "--clobber", check=True)
        fix = WORK / f"fix{n}.mp4"
        vid.hazirla(WORK / "video.mp4", fix, guvenli=True)
        gh("release", "upload", f"hazir-{bid}", str(fix), "--clobber", check=True)
        return f"{taban}/fix{n}.mp4"

    print(f"Paylaşılıyor: {bid} {sec['title']} (slot: '{a.slot}')")
    # Instagram yönlendirmeli (GitHub Release) linkleri çekemeyebilir: önce bölümün doğrudan linki
    adaylar = [u for u in (sec.get("video_url"), f"{taban}/video.mp4") if u]
    for i, url in enumerate(adaylar):
        try:
            print("video linki:", url)
            media_id, perma = y.paylas(url, aciklama(sec), yeniden_kodla)
            break
        except publisher.IGHata as e:
            print(f"Instagram hatası ({url}): {e}", file=sys.stderr)
            if getattr(e, "asama", "") == "publish" or i == len(adaylar) - 1:
                raise
    simdi = saat_kapisi.simdi()
    kayit = {"id": bid, "tarih": simdi.strftime("%Y-%m-%d"), "saat": simdi.strftime("%H:%M"),
             "slot": a.slot or "", "media_id": media_id, "permalink": perma}
    # önce Release notuna yaz (push başarısız olsa bile kayıt kaybolmasın), sonra dosyaya
    gh("release", "edit", f"hazir-{bid}", "--notes", "paylasildi " + json.dumps(kayit, ensure_ascii=False))
    liste = kayitlar()
    liste.append(kayit)
    kayit_yaz(liste)
    print("PAYLAŞILDI:", perma or media_id)
    cikti(id=bid)
    return 0


def k_temizle(a):
    tag = f"hazir-{a.id}"
    if release(tag):
        gh("release", "delete", tag, "--cleanup-tag", "--yes")
        print(f"{tag} silindi.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    s = ap.add_subparsers(dest="komut", required=True)
    s.add_parser("dogrula").set_defaults(f=k_dogrula)
    s.add_parser("status").set_defaults(f=k_status)
    s.add_parser("pick-prepare").set_defaults(f=k_pick_prepare)
    for ad, f in (("build", k_build), ("caption", k_caption), ("temizle", k_temizle), ("prompt", k_prompt)):
        p = s.add_parser(ad)
        p.add_argument("id")
        p.set_defaults(f=f)
    p = s.add_parser("publish")
    p.add_argument("--slot", default="")
    p.set_defaults(f=k_publish)
    a = ap.parse_args()
    try:
        return a.f(a)
    except Exception as e:  # noqa: BLE001
        print(f"HATA: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
