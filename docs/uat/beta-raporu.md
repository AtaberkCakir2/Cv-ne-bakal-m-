# Beta / UAT raporu (T-082)

> **ŞABLON:** Beta 28.12.2026 – 10.01.2027 arasında yapılır; bu dosya 10.01.2027'de doldurulur ([beta-uat-plani.md](beta-uat-plani.md) §7). `…` ile gösterilen yerler ölçüm sonuçlarıyla değiştirilir; tahmini ya da uydurma sayı yazılmaz. Serbest metin cevaplarındaki kişisel bilgi rapora alınmadan silinir (plan §8).

## 1. Özet

- **Dönem:** 28.12.2026 – 10.01.2027 · **Ortam:** production web + Windows / macOS masaüstü (karar #46; mobil ölçüme katılmadı)
- **Katılımcı:** … kayıt, … oturum, … geçerli anket
- **Çıkış kararı:** … (Geçti / Geçmedi; geçmediyse 11.01 ekip toplantısı, plan §7)

## 2. Ölçümler

Sayılar `backend/scripts/beta_olcum.py` çıktısından alınır (komutlar §6).

| Ölçüm | Sonuç | Hedef | Durum |
|---|---|---|---|
| SUS ortalaması (%95 GA) | … (…–…) | ≥ 70 | … |
| Görev tamamlama, yardımsız | G1 … · G2 … · G3 … · G4 … · G5 … · G6 … | her görevde ≥ %90 | … |
| Görev süresi (medyan) | G1 … · G2 … · G3 … (bekleme hariç; bekleme …) · G4 … · G5 … · G6 … | bilgi amaçlı | — |
| Analiz başarı oranı | … done / … failed → … | ≥ %95 | … |
| Sonucun doğruluğu (E1, 1–5) | … (n=…) | bilgi amaçlı | — |
| Açık `beta` hatası | P0 … · P1 … · P2 … · P3 … | P0 = 0 | … |

**Kendi CV'si / örnek CV (E7):** `--grup "hangi cv"` çıktısına göre SUS ve E1 iki grup için ayrı: kendi CV'si … (n=…), örnek CV … (n=…). Örnek CV sonuçları sentetik test setine yakın olduğu için ayrı yorumlanır (TÜBİTAK taslağı R5).

## 3. En sık yaşanan 5 sorun

| # | Sorun | Görev / ekran | Kaç katılımcı | Derece | Ne yapıldı (issue / PR) |
|---|---|---|---|---|---|
| 1 | … | … | … | … | … |
| 2 | … | … | … | … | … |
| 3 | … | … | … | … | … |
| 4 | … | … | … | … | … |
| 5 | … | … | … | … | … |

## 4. Beta içinde düzeltilenler

`beta` etiketli kapanan issue'lar ve düzelten PR'lar (T-084). Her düzeltmeden sonra regresyon turu (backend testleri, web lint/derleme, masaüstü `--smoke`) tekrarlandı.

- …

## 5. v1.1'e kalanlar

P2/P3 ve beta içinde yetişmeyen işler; T-100 yol haritasına aktarılır.

- …

## 6. Yöntem ve sınırlılıklar

- Ölçüm komutları (backend/ klasöründe; CSV'ler kişisel veri içermez, repoya konmaz):
  - `python scripts/beta_olcum.py --anket anket.csv --grup "hangi cv"` (aynı komut `--grup "platform"` ile E4'e göre de çalıştırılabilir)
  - `python scripts/beta_olcum.py --gozlem gozlem.csv`
  - `python scripts/beta_olcum.py --analiz 2026-12-28 2027-01-10` (production veritabanı)
  - `gh issue list --label beta --state all --limit 200 --json number,title,state,labels`
- Serbest metin soruları (E5, E6) betikte basılmaz; rapora elle, kişisel bilgiden temizlenerek alınır.
- SUS maddeleri ekibin kendi çevirisidir ve ayrıca geçerlenmedi (plan §8).
- G1, TÜBİTAK taslağındaki "kayıt ol ve e-posta adresini doğrula" yerine "kayıt ol ve giriş yap" olarak ölçüldü: v1.0'da e-posta gönderilmiyor (karar #51, plan §5). Şifresini unutup başka adresle yeni hesap açan katılımcılarda G6 "ölçülmedi" sayıldı ve oranların paydasına girmedi (… katılımcı).
- Etik kurul başvurusu yapılmadı (karar #47); sonuçlar bilimsel yayında kullanılmaz.
- Katılımcılar gönüllü öğrencilerdir; örneklem rastgele değildir ve küçüktür.
- …
