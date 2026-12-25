#!/usr/bin/env python3
"""Günlük istatistik raporu (yalnızca OKUR, hiçbir şey paylaşmaz).

Hesabın takipçi sayısını ve son paylaşılan Reels'lerin izlenme / erişim / beğeni / yorum /
kaydetme / paylaşım sayılarını Instagram Graph API'den çeker; state/rapor.json'a yazar.
Takipçi geçmişi gün gün tutulur, böylece hangi bölümden sonra takipçi geldiği görülür.

CLI: python rapor.py            # raporu üret, state/rapor.json'u güncelle, özeti yazdır
"""
import datetime as dt
import json
import os
import sys

import publisher

KAYIT = os.path.join(os.path.dirname(__file__), "state", "posted.json")
RAPOR = os.path.join(os.path.dirname(__file__), "state", "rapor.json")
SON_KAC = 14
METRIKLER = ["views", "reach", "likes", "comments", "saved", "shares", "total_interactions",
             "ig_reels_avg_watch_time"]


def _oku(yol, varsayilan):
    try:
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return varsayilan


def medya_istatistik(y, media_id):
    """Önce tüm metrikleri birlikte ister; olmazsa tek tek dener (desteklenmeyen metrik tüm isteği bozmasın)."""
    sonuc, hatalar = {}, []
    try:
        r = y._get(f"{media_id}/insights", metric=",".join(METRIKLER))
        for m in r.get("data", []):
            sonuc[m["name"]] = (m.get("values") or [{}])[0].get("value", m.get("total_value", {}).get("value"))
        return sonuc, hatalar
    except publisher.IGHata as e:
        hatalar.append(str(e)[:120])
    for met in METRIKLER:
        try:
            r = y._get(f"{media_id}/insights", metric=met)
            for m in r.get("data", []):
                sonuc[m["name"]] = (m.get("values") or [{}])[0].get("value")
        except publisher.IGHata:
            pass
    if not sonuc:
        try:  # en azından beğeni/yorum sayıları (insights izni yoksa)
            r = y._get(media_id, fields="like_count,comments_count")
            sonuc = {"likes": r.get("like_count"), "comments": r.get("comments_count")}
        except publisher.IGHata as e:
            hatalar.append(str(e)[:120])
    return sonuc, hatalar


def main():
    y = publisher.ortamdan()
    simdi = dt.datetime.now(dt.timezone(dt.timedelta(hours=3)))
    hesap = y._get(y.uid, fields="username,followers_count,follows_count,media_count")
    rapor = _oku(RAPOR, {"takipci_gecmisi": [], "bolumler": {}})
    gun = simdi.strftime("%Y-%m-%d")
    gecmis = [g for g in rapor.get("takipci_gecmisi", []) if g.get("tarih") != gun]
    gecmis.append({"tarih": gun, "saat": simdi.strftime("%H:%M"), "takipci": hesap.get("followers_count"),
                   "gonderi": hesap.get("media_count")})
    rapor["takipci_gecmisi"] = gecmis[-120:]
    rapor["hesap"] = {"kullanici": hesap.get("username"), "takipci": hesap.get("followers_count"),
                      "takip_edilen": hesap.get("follows_count"), "gonderi": hesap.get("media_count")}
    rapor["guncellendi"] = simdi.strftime("%Y-%m-%d %H:%M")
    kayitlar = _oku(KAYIT, [])
    kayitlar = kayitlar if isinstance(kayitlar, list) else kayitlar.get("posted", [])
    bolumler = rapor.get("bolumler", {})
    for k in kayitlar[-SON_KAC:]:
        mid = k.get("media_id")
        if not mid:
            continue
        ist, hatalar = medya_istatistik(y, mid)
        bolumler[k["id"]] = {"tarih": k.get("tarih"), "permalink": k.get("permalink"), **ist}
        if hatalar and not ist:
            bolumler[k["id"]]["hata"] = hatalar[-1]
    rapor["bolumler"] = dict(sorted(bolumler.items()))
    with open(RAPOR, "w", encoding="utf-8") as f:
        json.dump(rapor, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"@{hesap.get('username')}: {hesap.get('followers_count')} takipçi, {hesap.get('media_count')} gönderi")
    if len(gecmis) > 1:
        print(f"dünden bu yana takipçi farkı: {gecmis[-1]['takipci'] - gecmis[-2]['takipci']:+d}")
    for bid, b in list(rapor["bolumler"].items())[-SON_KAC:]:
        print(bid, b.get("tarih"), {k: v for k, v in b.items() if k not in ("tarih", "permalink")})


if __name__ == "__main__":
    try:
        main()
    except publisher.IGHata as e:
        print(f"HATA: {e}", file=sys.stderr)
        sys.exit(1)
