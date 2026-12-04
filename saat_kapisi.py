#!/usr/bin/env python3
"""Saat kapısı: "şimdi paylaşım vakti mi?" kararını verir. Yalnızca standart kütüphane.

Kurallar
- Vakitler kanal/slotlar.txt içinde ("17:45" ya da "11:20,17:35").
- Şu andan önceki EN SON vakit seçilir.
- O vakit için bugün kayıt yoksa, sonraki vakte (sonuncu için 23:30'a) gelinmediyse
  ve vakitten en fazla 180 dk geçtiyse paylaşılır.
- Kaçırılan vakit telafi edilmez (aynı anda iki video çıkmasın).
- slot == "" olan kayıtlar (elle/zorla paylaşım) hiçbir vakti doldurmaz.
- assets/yayinda dosyası yoksa robot paylaşmaz.
"""
import argparse
import json
import os
import sys
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Istanbul")
KOK = Path(__file__).resolve().parent
GEC_TELAFI_DK = 180
GUN_SONU = "23:30"


def slotlari_oku(yol=None):
    yol = Path(yol) if yol else KOK / "kanal" / "slotlar.txt"
    satirlar = []
    for satir in yol.read_text(encoding="utf-8").splitlines():
        satir = satir.split("#", 1)[0].strip()
        if satir:
            satirlar.append(satir)
    cikti = set()
    for parca in ",".join(satirlar).split(","):
        parca = parca.strip()
        if parca:
            cikti.add(datetime.strptime(parca, "%H:%M").strftime("%H:%M"))
    return sorted(cikti)


def kayitlari_oku(yol=None):
    yol = Path(yol) if yol else KOK / "state" / "posted.json"
    if not yol.exists():
        return []
    ham = yol.read_text(encoding="utf-8").strip()
    return json.loads(ham) if ham else []


def _dt(gun, hhmm):
    s = datetime.strptime(hhmm, "%H:%M")
    return datetime.combine(gun, time(s.hour, s.minute), tzinfo=TZ)


def karar(now, slotlar, kayitlar):
    """(paylas: bool, slot: str, neden: str)"""
    if not slotlar:
        return False, "", "slot tanımlı değil"
    gecmis = [s for s in slotlar if _dt(now.date(), s) <= now]
    if not gecmis:
        return False, "", "bugünün ilk vakti henüz gelmedi"
    slot = gecmis[-1]
    bugun = now.strftime("%Y-%m-%d")
    if any(k.get("tarih") == bugun and k.get("slot") == slot for k in kayitlar):
        return False, slot, f"{slot} vakti için paylaşım zaten var"
    sonraki = [s for s in slotlar if s > slot]
    sinir = _dt(now.date(), sonraki[0] if sonraki else GUN_SONU)
    if now >= sinir:
        return False, slot, f"{slot} vakti kaçırıldı (sonraki vakte gelindi), telafi yok"
    if now - _dt(now.date(), slot) > timedelta(minutes=GEC_TELAFI_DK):
        return False, slot, f"{slot} vakti {GEC_TELAFI_DK} dk'dan fazla geçti, telafi yok"
    return True, slot, f"{slot} vakti geldi"


def yayinda_mi():
    return (KOK / "assets" / "yayinda").exists()


def simdi():
    return datetime.now(TZ)


def _cikti_yaz(paylas, slot):
    yol = os.environ.get("GITHUB_OUTPUT")
    if yol:
        with open(yol, "a", encoding="utf-8") as f:
            f.write(f"paylas={'true' if paylas else 'false'}\nslot={slot}\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--zorla", action="store_true", help="vakte bakmadan paylaş (slot boş yazılır)")
    ap.add_argument("--simdi", help="test için 'YYYY-MM-DD HH:MM' (İstanbul saati)")
    a = ap.parse_args(argv)

    if not yayinda_mi():
        print("assets/yayinda yok: kanal henüz yayında değil, paylaşım yapılmayacak.")
        _cikti_yaz(False, "")
        return 0
    if a.zorla:
        print("ZORLA: vakit kontrolü atlandı, slot boş yazılacak.")
        _cikti_yaz(True, "")
        return 0
    now = simdi() if not a.simdi else datetime.strptime(a.simdi, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
    paylas, slot, neden = karar(now, slotlari_oku(), kayitlari_oku())
    print(f"[{now:%Y-%m-%d %H:%M}] {'EVET' if paylas else 'HAYIR'}: {neden}")
    _cikti_yaz(paylas, slot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
