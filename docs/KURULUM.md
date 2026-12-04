# Kurulum (10 yaşındaki birine anlatır gibi)

Robotu bir **postacı** gibi düşün. Sen videoyu yaparsın, robot her gün **17:45'te** Instagram'a götürür.

## 1 — Robotu repoya koy (bir kere)
1. github.com/halicimalik-prog/aksoy-kardesler-reels → **Add file → Create new file**
2. Dosya adı kutusuna aynen yaz: `.github/workflows/robot.yml` (eğik çizgiler klasör açar)
3. `robot.yml` dosyasını Not Defteri ile aç → Ctrl+A → Ctrl+C → GitHub'daki büyük kutuya Ctrl+V
4. **Commit changes** → tekrar **Commit changes**
5. Robot birkaç dakika içinde eksik klasörleri (bölümler, motor, belgeler) kendisi kurar. Actions sekmesinde yeşil "kurulum-hazirla" görürsün.

## 2 — Instagram'ı hazırla
Instagram → Ayarlar → Hesap türü → **Profesyonel hesaba geç** (İçerik üretici). Kullanıcı adını not et.

## 3 — Anahtarı al (Meta)
1. developers.facebook.com → My Apps → **Create App** → ad ver.
2. **Instagram** ürününü ekle → **API setup with Instagram login**.
3. Instagram hesabını bağla (gerekirse "Instagram Tester" daveti → Instagram uygulamasından kabul).
4. İzinler: `instagram_business_basic`, `instagram_business_content_publish`.
5. **Generate token** → `IG...` ile başlayan uzun anahtarı ve **Instagram User ID**'yi kopyala.

## 4 — Anahtarı GitHub'a koy
Repo → **Settings → Secrets and variables → Actions**
- Secrets: `IG_USER_ID`, `IG_ACCESS_TOKEN`
- Variables: `IG_USERNAME` (başında @ olmadan)

## 5 — Dene (paylaşım yapmaz)
Actions → **Robot → Run workflow → gorev: test**. Yeşilse her şey tamam.

## 6 — Video
Higgsfield'da bölüm videosunu üret → `videos/001.mp4` adıyla yükle (Add file → Upload files; büyükse Releases'te `kaynak-001` etiketiyle).
Robot kendisi hazırlar, 3 günlük stok tutar.

## 7 — Yayına al
1. Add file → Create new file → ad: `assets/yayinda` → boş bırak → Commit.
2. Actions → Robot → Run workflow → **gorev: nabiz** (bir kere; sonra kendini yeniler).
3. İlk deneme: **gorev: paylas**, **zorla** işaretli. Reel Instagram'da çıkmalı.
