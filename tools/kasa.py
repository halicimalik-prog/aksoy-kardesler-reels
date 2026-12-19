#!/usr/bin/env python3
"""Aksoy Kardeşler overlay: KASA kutusu, BÖLÜM rozeti, açılış kancası, kartlar
(mesaj / tabela / banner), son kart ve coin / ka-ching sesleri.

Kullanım: python3 kasa.py girdi.mp4 cikti.mp4 ev.json

ev.json:
{
 "start": 12910470,
 "events": [{"t": 9.4, "delta": -250, "label": "Kiracı sicil sorgusu"}],
 "hook": "Kiracı Tarık'ı tanıyor mu?!",          # ilk 2.4 sn
 "badge": "BÖLÜM 14",
 "end_card": true | ["SEZON 1 SONU", "2. Sezon: KEÇİÖREN", "TAKİP ET!"],
 "end_len": 2.6,
 "cards": [{"t0": 25.3, "t1": 28.4, "style": "msg|sign|banner",
            "header": "Yeni mesaj - BAHATTİN", "text": "Arsa ihalesi pazartesi.", "y": 1120}]
}
Videonun kendisi 1080x1920 olmalı (altyazılı ara çıktı).
"""
import json, subprocess, sys, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 24, 48000
FD = "/usr/share/fonts/truetype/higgsfield/"
def font(sz, w="ExtraBold"):
    for n in (f"Montserrat-{w}.ttf", "Montserrat-ExtraBold.ttf", "Montserrat-Bold.ttf"):
        if os.path.exists(FD + n):
            return ImageFont.truetype(FD + n, sz)
    return ImageFont.load_default()

F_BADGE, F_KL, F_KA = font(34), font(34), font(66)
F_D, F_L = font(56), font(34, "SemiBold")
F_HOOK, F_END1, F_END2 = font(78), font(80), font(60)
F_MH, F_MT = font(36, "SemiBold"), font(58)

def tl(n):
    s = f"{abs(int(round(n))):,}".replace(",", ".")
    return ("-" if n < 0 else "") + s + " TL"

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def ctext(d, y, text, f, fill, stroke=0, sc=(0, 0, 0, 255)):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc)

def main(src, dst, evp):
    ev = json.load(open(evp))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", src]).decode().strip())
    n = int(round(dur * FPS))
    events = sorted(ev.get("events", []), key=lambda e: e["t"])
    start = ev.get("start", 0)
    end_len = ev.get("end_len", 2.6)
    endc = ev.get("end_card", True)
    if endc is True: endc = ["Devamı yarın 17:45", "TAKİP ET, KAÇIRMA!"]
    cards = ev.get("cards", [])

    def balance(t):
        b = start
        for e in events:
            if t >= e["t"] + 0.8: b += e["delta"]
            elif t >= e["t"]: b += e["delta"] * (t - e["t"]) / 0.8
        return b

    def state(t):
        b = int(round(balance(t)))
        act = [i for i, e in enumerate(events) if e["t"] <= t < e["t"] + 2.6]
        hook = ev.get("hook") if t < 2.4 else None
        hk_a = 255 if t < 2.1 else int(255 * max(0, (2.4 - t) / 0.3))
        cs = tuple(i for i, c in enumerate(cards) if c["t0"] <= t < c["t1"])
        end = bool(endc) and t >= dur - end_len
        return (b, tuple(act), hook, hk_a if hook else 0, cs, end)

    def draw(st):
        b, act, hook, hk_a, cs, end = st
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if end:
            d.rectangle([0, 0, W, H], fill=(0, 0, 0, 150))
        # rozet
        if ev.get("badge"):
            bw = d.textlength(ev["badge"], font=F_BADGE) + 36
            d.rounded_rectangle([28, 96, 28 + bw, 150], 10, fill=(220, 30, 40, 235))
            d.text((46, 102), ev["badge"], font=F_BADGE, fill="white")
        # kasa
        d.rounded_rectangle([250, 86, 830, 232], 18, fill=(15, 18, 24, 205))
        ctext(d, 96, "KASA", F_KL, (255, 205, 40, 255))
        ctext(d, 140, tl(b), F_KA, "white")
        for i in act:
            e = events[i]
            pos = e["delta"] >= 0
            txt = ("+" if pos else "−") + tl(abs(e["delta"]))
            ctext(d, 250, txt, F_D, (60, 220, 90, 255) if pos else (255, 70, 70, 255), 4)
            if e.get("label"):
                ctext(d, 318, e["label"], F_L, "white", 3)
        for i in cs:
            c = cards[i]; y = c.get("y", 1120); st_ = c.get("style", "msg")
            if st_ == "msg":
                lines = wrap(d, c["text"], F_MT, 820)
                h = 90 + 70 * len(lines)
                d.rounded_rectangle([90, y, 990, y + h], 26, fill=(255, 255, 255, 245))
                d.text((130, y + 26), c.get("header", ""), font=F_MH, fill=(110, 110, 110, 255))
                for k, l in enumerate(lines):
                    d.text((130, y + 78 + 70 * k), l, font=F_MT, fill="black")
            elif st_ == "sign":
                lines = wrap(d, c["text"], F_MT, 820)
                h = 70 + 72 * len(lines)
                d.rounded_rectangle([70, y, 1010, y + h], 14, fill=(120, 72, 36, 250), outline=(70, 40, 18, 255), width=10)
                for k, l in enumerate(lines):
                    ctext(d, y + 34 + 72 * k, l, F_MT, (255, 238, 200, 255))
                if c.get("header"):
                    ctext(d, y - 56, c["header"], F_L, "white", 3)
            else:  # banner
                lines = wrap(d, c["text"], F_HOOK, 900)
                h = 50 + 92 * len(lines)
                d.rounded_rectangle([40, y, 1040, y + h], 22, fill=(20, 140, 60, 235))
                for k, l in enumerate(lines):
                    ctext(d, y + 24 + 92 * k, l, F_HOOK, (255, 230, 60, 255), 4)
        if hook:
            lines = wrap(d, hook, F_HOOK, 940)
            h = 60 + 94 * len(lines)
            y0 = 560
            d.rectangle([0, y0, W, y0 + h], fill=(0, 0, 0, int(160 * hk_a / 255)))
            for k, l in enumerate(lines):
                ctext(d, y0 + 30 + 94 * k, l, F_HOOK, (255, 215, 0, hk_a), 4, (0, 0, 0, hk_a))
        if end:
            y = 760
            for k, l in enumerate(endc):
                f = F_END1 if k == 0 else F_END2
                col = (255, 215, 0, 255) if k == 0 else "white"
                for ll in wrap(d, l, f, 980):
                    ctext(d, y, ll, f, col, 5); y += f.size + 34
        return im.tobytes()

    # ses efektleri
    sfx = np.zeros(int(dur * SR) + SR, dtype=np.float32)
    tt = np.arange(int(0.9 * SR)) / SR
    def put(at, sig):
        i = int(at * SR); j = min(len(sfx), i + len(sig)); sfx[i:j] += sig[: j - i]
    for e in events:
        if e["delta"] >= 0:   # ka-ching
            for k, (f0, a) in enumerate([(2093, .5), (2637, .45), (3136, .3)]):
                sig = a * np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 5) + .15 * a * np.sin(2 * np.pi * 2 * f0 * tt) * np.exp(-tt * 9)
                put(e["t"] + 0.09 * (k > 0), sig)
            nz = np.random.default_rng(1).normal(0, .25, int(.12 * SR)) * np.exp(-np.arange(int(.12 * SR)) / SR * 30)
            put(e["t"], nz.astype(np.float32))
        else:                 # coin düşmesi
            for k, (dt, a) in enumerate([(0, .6), (.17, .45), (.29, .33), (.37, .24), (.43, .16), (.47, .1)]):
                s = int(.12 * SR); x = np.arange(s) / SR
                sig = a * (np.sin(2 * np.pi * 4200 * x) + .6 * np.sin(2 * np.pi * 6100 * x)) * np.exp(-x * 45)
                put(e["t"] + dt, sig)
    sfx = np.clip(sfx * 0.55, -1, 1)
    sw = dst + ".sfx.wav"
    with wave.open(sw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((sfx * 32767).astype("<i2").tobytes())

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", sw, "-filter_complex",
           "[0:v][1:v]overlay=0:0:eof_action=pass[v];[0:a][2:a]amix=inputs=2:normalize=0:duration=first[a]",
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", dst]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cache = {}
    for i in range(n):
        st = state(i / FPS)
        if st not in cache:
            if len(cache) > 400: cache.clear()
            cache[st] = draw(st)
        p.stdin.write(cache[st])
    p.stdin.close(); p.wait()
    os.remove(sw)
    if p.returncode: sys.exit("ffmpeg hata")
    print("ok", dst, "final balance", tl(balance(dur + 5)))

if __name__ == "__main__":
    main(*sys.argv[1:4])
