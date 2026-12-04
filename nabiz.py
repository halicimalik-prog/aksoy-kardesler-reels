#!/usr/bin/env python3
"""Nabız: ~5 sa 40 dk boyunca 5 dakikada bir saat kapısına bakar, vakit gelmişse paylaşım iş akışını tetikler,
süre dolmadan kendi yeni örneğini başlatır (GitHub cron'u güvenilmez olduğu için asıl zamanlayıcı budur)."""
import os
import subprocess
import time

import saat_kapisi

SURE_SN = 5 * 3600 + 40 * 60
ARALIK_SN = 300
TETIK_SONRASI_BEKLEME_SN = 600


def sh(*komut):
    return subprocess.run(komut, capture_output=True, text=True)


def main():
    bitis = time.time() + SURE_SN
    print(f"Nabız başladı, {SURE_SN // 60} dk çalışacak.", flush=True)
    while time.time() < bitis:
        sh("git", "pull", "--ff-only", "--quiet")  # posted.json güncel olsun
        try:
            paylas, slot, neden = saat_kapisi.karar(
                saat_kapisi.simdi(), saat_kapisi.slotlari_oku(), saat_kapisi.kayitlari_oku()
            )
        except Exception as e:  # noqa: BLE001
            print(f"karar hatası: {e}", flush=True)
            paylas, slot, neden = False, "", "hata"
        if paylas and saat_kapisi.yayinda_mi():
            r = sh("gh", "workflow", "run", "robot.yml", "-f", "gorev=paylas")
            print(f"{neden} -> paylaşım tetiklendi (rc={r.returncode}) {r.stderr.strip()}", flush=True)
            time.sleep(TETIK_SONRASI_BEKLEME_SN)
        else:
            print(f"{saat_kapisi.simdi():%H:%M} bekle: {neden}", flush=True)
            time.sleep(ARALIK_SN)
    r = sh("gh", "workflow", "run", "robot.yml", "-f", "gorev=nabiz", "-f", "devral=true")
    print(f"Yeni nabız örneği başlatıldı (rc={r.returncode}) {r.stderr.strip()}", flush=True)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
