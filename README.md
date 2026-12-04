# Aksoy Kardeşler Gayrimenkul — Instagram Reels Robotu

İki emlakçı kardeşin 10.000.000 TL ile al-sat / kiralama / arsa serüvenini anlatan, **günde 1 Reels (17:45, Türkiye saati)**
paylaşan tam otomatik robot. Çalışma yeri: GitHub Actions (bilgisayarın açık olmak zorunda değil). Paylaşım: resmî Instagram Graph API.

## Nasıl çalışır
| Parça | Görev |
|---|---|
| `episodes/NNN_slug.json` | Bölüm: senaryo, Higgsfield promptları, açıklama, etiketler, kasa hesabı |
| `videos/NNN.mp4` (ya da `kaynak-NNN` Release) | Higgsfield'da ürettiğin bitmiş video |
| `.github/workflows/robot.yml` | Tek iş akışı; Actions → Robot → Run workflow → görev seç (test / paylas / hazirla / nabiz / kurulum / token-yenile) |
| **hazirla** görevi | Videoyu 1080×1920 / 30 fps / H.264+AAC'ye çevirir, `hazir-NNN` Release'ine koyar. Önde 3 günlük stok tutar |
| **paylas** görevi | `saat_kapisi.py` "vakit mi?" der → videoyu Instagram'a Reel yükler → `state/posted.json` yazar → commit/push → eski Release'i siler |
| **nabiz** görevi | GitHub cron'u güvenilmez olduğu için asıl zamanlayıcı: 5 dk'da bir vakte bakar, kendini her ~5,7 saatte yeniler |
| **test** görevi | Paylaşım yapmadan hesap, kota, araçlar ve bölümleri kontrol eder |
| **token-yenile** görevi | `IG...` anahtarını ayda 2 kez yeniler (GH_PAT gerekir) |

Güvenlik ağları: hesap kilidi (`IG_USERNAME` eşleşmezse paylaşmaz), `assets/yayinda` bayrağı (yoksa paylaşmaz),
kaçırılan vakit telafi edilmez (en fazla 180 dk geç), transcoding hatasında (2207082) ffmpeg ile yeniden kodlayıp en çok 4 deneme,
`media_publish` asla tekrar denenmez, kapsayıcı PUBLISHED ise paylaşım yapılmış sayılır, push başarısız olsa bile kayıt Release notundan onarılır.

## Gerekli ayarlar (Settings → Secrets and variables → Actions)
- Secret `IG_USER_ID` — Instagram hesap kimliği
- Secret `IG_ACCESS_TOKEN` — `IG...` (Instagram ile giriş) ya da `EAA...` (Facebook ile giriş)
- Variable `IG_USERNAME` — hesabın kullanıcı adı (hesap kilidi)
- İsteğe bağlı Secret `GH_PAT` — yalnızca anahtar yenileme için (fine-grained, bu repoda "Secrets: write")

Adım adım tarif: [docs/KURULUM.md](docs/KURULUM.md). Karakterler ve seri kuralları: [docs/SENARYO.md](docs/SENARYO.md).

## Günlük kullanım
```
python3 daily.py prompt 003     # Higgsfield'a yapıştırılacak sahne promptları + açıklama
python3 daily.py dogrula        # bölüm dosyaları + kasa zinciri + araçlar
python3 -m unittest discover -s tests
```
Yeni bölüm eklemek: `episodes/011_slug.json` (aynı alanlar; `kasa_once` önceki bölümün `kasa_sonra`sına eşit olmalı).

## Notlar
- Hikâye kurgudur; rakamlar örnektir, yatırım tavsiyesi değildir. Açıklamaya yapay zekâ ve kurgu notu otomatik eklenir.
- Instagram'ın "yapay zekâ etiketi" anahtarını uygulamada ayrıca açman önerilir (API bunu ayarlayamaz).
- Higgsfield API'si abonelikten ayrı, dolar bakiyeli ayrı bir hesaptır; bu sürümde videoları abonelikle elle üretirsin.
