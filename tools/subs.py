#!/usr/bin/env python3
"""speakers.json (dubbing: {"lines":[{"at":[a,b],"who":..,"says":..}]}) -> ASS altyazı (1080x1920).
Kullanım: python3 subs.py speakers.json subs.ass"""
import json, sys

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def main(src, dst):
    lines = json.load(open(src))["lines"]
    out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: S,Montserrat ExtraBold,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,1,2,70,70,600,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ls = sorted(lines, key=lambda l: l["at"][0])
    for i, l in enumerate(ls):
        a, b = l["at"]; b = b + 0.3
        if i + 1 < len(ls): b = min(b, ls[i + 1]["at"][0] - 0.02)
        txt = l.get("says") or l.get("heard") or ""
        out.append(f"Dialogue: 0,{ts(a)},{ts(b)},S,,0,0,0,,{txt}")
    open(dst, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(len(ls), "subs")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
