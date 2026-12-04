"""Video hazırlama: Higgsfield çıktısını Instagram Reels'e uygun hale getirir (ffmpeg gerekir)."""
import json
import subprocess
from pathlib import Path

EN_FAZLA_SN = 90
EN_AZ_SN = 3


def _calistir(komut):
    r = subprocess.run(komut, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{komut[0]} hata verdi:\n{r.stderr[-1500:]}")
    return r.stdout


def bilgi(yol):
    out = _calistir(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(yol)])
    j = json.loads(out)
    video = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise RuntimeError("Dosyada görüntü akışı yok")
    return {
        "sure": float(j["format"].get("duration", 0)),
        "ses_var": any(s["codec_type"] == "audio" for s in j["streams"]),
        "en": int(video["width"]),
        "boy": int(video["height"]),
    }


def hazirla(kaynak, hedef, guvenli=False):
    """1080x1920, 30 fps, H.264 Main + AAC 48 kHz, faststart, <= 90 sn. `guvenli`: transcoding hatası sonrası."""
    b = bilgi(kaynak)
    if b["sure"] < EN_AZ_SN:
        raise RuntimeError(f"Video çok kısa ({b['sure']:.1f} sn)")
    komut = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(kaynak)]
    if not b["ses_var"]:
        komut += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p"
    komut += ["-vf", vf, "-map", "0:v:0", "-map", "0:a:0" if b["ses_var"] else "1:a:0"]
    komut += ["-c:v", "libx264", "-profile:v", "main", "-level", "4.0", "-preset", "veryfast", "-crf", "20" if not guvenli else "23"]
    if guvenli:
        komut += ["-maxrate", "5M", "-bufsize", "10M", "-g", "60", "-bf", "2"]
    komut += ["-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k", "-movflags", "+faststart",
              "-t", str(EN_FAZLA_SN), "-shortest", str(hedef)]
    _calistir(komut)
    sonuc = bilgi(hedef)
    if sonuc["sure"] > EN_FAZLA_SN + 0.5:
        raise RuntimeError("Çıktı 90 sn'yi aşıyor")
    return sonuc


if __name__ == "__main__":
    import sys
    print(hazirla(Path(sys.argv[1]), Path(sys.argv[2])))
