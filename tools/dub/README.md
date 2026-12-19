# Bölüm üretim hattı (Higgsfield sandbox)
1. Klipler: seedance_2_0_mini, 480p, 9:16, 11 sn, generate_audio, genre comedy. Prompta karakter tarifleri + "Only X, Y ... no other people" + kıyafet kilidi. Bahattin finalden önce hep arkadan.
2. Kare kontrolü (ffmpeg hstack) + faster_whisper small ile ham replik zamanları.
3. Birleştir (fps=24, aresample 48k) → ~/redub/<ep>/video.mp4; `prep.py audio`; separate_stems (two) → ep/prep/sep.
4. spec.json + speakers_manual.json (bu klasördeki örneklere bak). Ses tarifleri toplamı ≤650 karakter; part end 24 fps kare sınırında.
5. prep2.sh: stems, picture, plan_parts, seed_parts_designed, cut_parts, klip upload (media_upload URL), seed/req.json.
6. generate_audio_batch (seed_audio_1_5) → seed/takes/P1-A.wav → takes.py trim/join → separate_stems seed/split/all.wav.
7. post2.sh: unjoin, evaluate_takes, seed_voices, redub_mix, mix.py, subs.py, ass (fontsdir=/usr/share/fonts/truetype/higgsfield), kasa.py, kare şeridi.
8. Whisper ile tekrar kelime kontrolü; hata varsa repliği sadeleştirip sadece sesi yeniden üret.
9. Final upload (yeni media_upload URL'si; aynı URL'ye ikinci PUT 412 verir) → media_confirm → episodes/NNN_*.json video_url.
Ses refleri: Kerem c9d77296-65b5-495b-bc2a-d6e14799f614 (@Audio1), Emre 3aa01e80-e7ca-482a-87bf-f7b762e4467f (@Audio2).
Görsel refler: Kerem 7668eae6-5eb6-4089-b8a0-2e151e0fccf3, Emre 001be0ce-01dd-482a-81dd-e8804d275cea, ofis 6f41b14f-710c-4116-88c9-179df9584d70, Tarık f3b44a6e-05e1-47e2-a9e9-44febe6f4d4d, kiracı 6c8d004e-5ec6-4343-ad35-bbb8eb632673, Bahattin ff432921-e045-41bf-9418-f8b9bfbc5dbb.
