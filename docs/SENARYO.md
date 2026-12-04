# Seri bibliyası

**Seri:** Aksoy Kardeşler Gayrimenkul · **Kasa:** 10.000.000 TL · **Format:** 30–40 sn dikey Reels, 4 sahne, her bölüm bir rakam ve bir ders.

## Kurallar (her bölümde geçerli)
1. Kasanın %20'si (2.000.000 TL) dokunulmaz.
2. Tapu kaydı temiz değilse almayız.
3. Hesabı her bölümde açık söyleriz.

## Karakterler (kanal/karakterler.json, `daily.py prompt` otomatik ekler)
- **Kerem Aksoy (36)** — abi, sakin, analitik, siyah defter, lacivert blazer.
- **Emre Aksoy (31)** — kardeş, enerjik, riske yatkın, elinde telefon, gri bomber.
- **Selma Hanım (45)** — muhasebeci, kâr ve vergi sözü onda.

## Bölüm haritası ve kasa defteri
| # | Bölüm | Kasa önce → sonra (TL) | Ders |
|---|---|---|---|
| 1 | 10 milyon TL'miz var | 10.000.000 → 10.000.000 | 3 kural |
| 2 | İlk daire | → 6.736.000 | Pazarlık + tapu kontrolü (3.200.000 + %2 harç 64.000) |
| 3 | Tadilat | → 6.486.000 | Bütçe: 90+80+60+20 bin = 250.000 |
| 4 | Satış, kâr | → 10.504.000 | 4.100.000 satış, 82.000 satıcı harcı, brüt kâr 504.000 |
| 5 | Kiralık daire | → 8.464.000 | 2.040.000 maliyet, kira 18.000/ay ≈ %10,6 brüt |
| 6 | Kiracı seçimi | 8.464.000 | Belge ve referans |
| 7 | Arsa | → 5.404.000 | 3 soru; 3.000.000 + 60.000 harç |
| 8 | Komisyon | → 5.474.000 | %2 = 70.000 (+KDV) |
| 9 | İpotekli daire | 5.474.000 | Tapu kaydı, haciz/ipotek |
| 10 | Dönem raporu | → 5.510.000 | Toplam maliyet değeriyle 10.610.000 (+610.000) |

Not: tapu harcı (alıcı %2, satıcı %2) ve komisyon (%2 + KDV) kurgu için yuvarlanmış örneklerdir; kâr vergisi bilerek hesaplanmamıştır
(Bölüm 4'te muhasebeciye bırakılır). Gerçek hayatta güncel mevzuata ve sözleşmeye bakılmalıdır.

## Sezon 2 fikirleri
Arsada proje geliştirme · kat karşılığı müteahhit pazarlığı · dükkân kiralama · kiracı sorunu (gecikme) · deprem yönetmeliği ve bina kontrolü ·
Emre'nin hatalı yatırımı (kural ihlali) · Kerem'in ilk büyük kaybı.

## Video üretim akışı (Higgsfield)
1. `python3 daily.py prompt 003` → her sahne için prompt + karakter kartı + Türkçe replik.
2. Higgsfield'da sahneleri üret (diyalog/ses destekleyen bir model seç; karakter tutarlılığı için karakter/referans özelliğini kullan).
3. Sahneleri CapCut gibi bir editörde birleştir, `ekran_yazisi` alanlarını ekrana yaz (yapay zekâ rakamları yazıda sık bozar; rakamları kurguda ekle).
4. 1080×1920, 30–40 sn mp4 olarak `videos/003.mp4` adıyla repoya yükle. Gerisini robot yapar.
