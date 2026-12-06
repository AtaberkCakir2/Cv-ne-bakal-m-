# infra/marka/ — Uygulama simgeleri — Sahibi: Ataberk

Tanıtım sayfasındaki logodan (`infra/landing/favicon.svg`: belge + büyüteç, turuncu `#cd5830`) üretilmiş mobil, masaüstü ve mağaza simgeleri. Marka her yerde aynı görünsün diye tek kaynak bu klasör. Dosyaları kullanan klasörler başkasının olduğu için buraya konur; sahipleri kendi klasörlerine kopyalar.

| Dosya | Boyut | Nereye | Sahibi |
|---|---|---|---|
| `mobil/icon.png` | 1024, köşesiz, şeffaflık yok | `mobile/assets/icon.png` (iOS, köşeleri sistem yuvarlar) | Burak |
| `mobil/android-icon-foreground.png` | 512, şeffaf | `mobile/assets/` (uyarlanabilir simge ön planı; çizim ortadaki güvenli dairenin içinde) | Burak |
| `mobil/android-icon-background.png` | 512, düz turuncu | `mobile/assets/` | Burak |
| `mobil/android-icon-monochrome.png` | 432, beyaz siluet | `mobile/assets/` (Android 13+ temalı simge; sistem boyar) | Burak |
| `mobil/splash-icon.png` | 1024, şeffaf köşeli | `mobile/assets/` | Burak |
| `mobil/favicon.png` | 48 | `mobile/assets/` (Expo web) | Burak |
| `masaustu/icon.png` | 1024, 64 px şeffaf kenar | `web/desktop/resources/icon.png` (electron-builder `.ico`/`.icns`'i bundan üretir) | Anıl |
| `magaza/play-store-512.png` | 512, köşesiz | Google Play Console → Mağaza girişi → Uygulama simgesi (go-live #41) | Burak |

**Burak, ayrıca:** `mobile/app.json` → `android.adaptiveIcon.backgroundColor` `#E6F4FE` (eski mavi) yerine `#cd5830`. Splash ekranı ayarlanıyorsa zemin de `#cd5830` veya beyaz olmalı.

## Yeniden üretmek

Logo değişirse önce `infra/landing/favicon.svg` ve `kaynak/*.svg` güncellenir, sonra repo kökünde:

```bash
node infra/marka/uret.mjs   # tests/e2e'de npm ci + npx playwright install chromium gerekli
```

Betik SVG'leri Playwright'ın Chromium'uyla çizip PNG olarak kaydeder (ek paket yok).

- `kaynak/kare.svg`: köşesiz tam kare (iOS ve Play), çizim %92.
- `kaynak/on-plan.svg`: Android ön planı. Görünüm kutusu büyütülerek çizim, maskeyle kesilmeyen güvenli dairenin (108 birimde 66 birim) içine sığdırıldı.
- `kaynak/tek-renk.svg`: Android temalı simge. Turuncu çizgiler boşluk olarak kesilir.
