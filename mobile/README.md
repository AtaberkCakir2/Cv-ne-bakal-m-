# mobile/ — Sahibi: Burak

Cv'ne Bakalım! mobil uygulaması: React Native (Expo SDK 58) + TypeScript. API istemcisi ve tipler web ile ortaktır.

## Çalıştırma

```bash
cd mobile
npm ci
npm start            # Expo Go ile telefonda QR kodu, veya `a` ile Android emülatörü
```

Denetimler: `npm run typecheck`, `npm run lint`, `npm test`. Testler (`tests/`) saf kuralları (form, CV dosyası,
yüzde ve talep metinleri) Node'un kendi test koşucusuyla sınar, ek paket gerekmez (Node ≥ 22.18). Web ile aynı olması
gereken kurallar (iyelik eki, onay sürümü, şifre sınırları) web'in dosyasıyla karşılaştırılır.
Ağ zaman aşımı, analiz yoklaması, renk kontrastı ve CV yükleme gövdesi de sınanır; yükleme gövdesi Expo'nun kendi
dönüştürücüsünden geçirilir (Expo'nun `fetch`'i React Native'in `{uri}` dosya parçasını göndermez).

API adresi `EXPO_PUBLIC_API_URL` ile verilir (`mobile/.env.local`, commit'lenmez). Verilmezse Android emülatöründe
`http://10.0.2.2:8000`, iOS simülatöründe `http://127.0.0.1:8000`. Gerçek telefonda bilgisayarın yerel ağ adresi
gerekir (ör. `EXPO_PUBLIC_API_URL=http://192.168.1.20:8000`) ve backend'in o adreste dinlemesi gerekir. Uygulama
tarayıcı olmadığı için CORS ayarı gerekmez.

## Android emülatöründe uçtan uca deneme (T-061, T-062; karar #46)

Uygulama mağazaya çıkmaz; emülatörde çalıştırılıp gösterilir. Gerekenler: Android Studio (SDK + bir emülatör, ör.
Pixel, API 35), çalışan API (`:8000`) ve worker (altyapı: kök `README.md`, `docker compose up -d`). Emülatörden bilgisayara
`10.0.2.2` ile ulaşılır.

```bash
cd mobile
npm ci
npm run android      # Expo emülatörü açar ve uygulamayı yükler
```

Deneme listesi (sentetik CV, ör. `ai/eval/dataset/synthetic/syn-004.pdf`, emülatöre sürükle-bırak ile kopyalanır):

1. Kayıt: üç onay kutusu zorunlu, yasal metin bağlantıları açılıyor; açık rıza sorulmuyor (karar #45).
2. Giriş → uygulamayı kapatıp aç: oturum sürüyor (refresh token güvenli depoda).
3. CV seç → pozisyon → yükle: bekleme ekranı; uygulama arka plana alınınca yoklama duruyor, öne gelince sürüyor.
4. Sonuç: uyum puanı, bulunanlar, talep oranlı eksikler, kaynaklar, sorumluluk reddi ve ilan/YouTube atfı.
5. Kaynak detayı → tarayıcıda açma; geri bildirim gönderme.
6. Hatalı yükleme (PDF olmayan dosya, 5 MB üstü): ipucu görünüyor, aynı dosya yeniden seçilebiliyor.
7. Geçmiş: liste, aşağı çekip yenileme, analiz silme.
8. Profil: ad ve hedef pozisyon kaydı, şifreyle hesap silme → giriş ekranına "hesabın ve tüm verilerin kalıcı olarak
   silindi" bilgisiyle dönüş (#288: silme anında ve kalıcı); aynı e-postayla yeniden kayıt olunabiliyor.
9. Açık ve koyu temada ekranlar okunuyor.
10. Yüklemeden sonra CV'nin önbellek kopyası silinmiş: Android Studio → Device Explorer → uygulamanın (Expo Go'da
    `host.exp.exponent`) `cache` klasöründeki `DocumentPicker` alt klasöründe PDF kalmamış (CLAUDE.md kural 5).
11. Oturum yenileme: girişten sonra API'yi yeniden başlatmadan access token'ın süresini bekle (15 dk; ya da yerel backend'i
    `ACCESS_TOKEN_TTL_MINUTES=1` ile başlat) → CV yükle: 401'den sonra token yenilenip yükleme bir kez tekrarlanıyor.
12. Ağ yokken (emülatörde uçak modu) yükleme ve sonuç ekranı: anlaşılır hata, uygulama çökmüyor.
13. Sonuç önbelleği (#294): 3. adımdaki CV'yi aynı pozisyon için tekrar yükle → bekleme ekranında beklemeden sonuç
    açılıyor, sonuç ilkiyle aynı ve geçmişte iki ayrı analiz görünüyor. (İlan istatistiği boş ortamda önbellek çalışmaz;
    analiz normal sıraya girer.)

Canlı backend'e karşı (T-096, Android): `mobile/.env.local` içine `EXPO_PUBLIC_API_URL=https://api.cvnebakalim.com`
yazılıp aynı liste tekrarlanır; hesap denemeden sonra profil ekranından silinir.

Sonuç ve bulunan hatalar görev dosyasındaki T-061/T-062 notuna yazılır.

## Yapı

| Dosya | İş |
|---|---|
| `src/api/client.ts` | `openapi-fetch` istemcisi, `unwrap`, `problemMessage` (web/src/api/client.ts ile aynı) |
| `src/api/schema.d.ts` | **Üretilir.** Tek kaynak `web/src/api/openapi.json`: `npm run gen:api` |
| `src/auth/session.ts` | Access token bellekte, 401'de tek seferlik yenileme (web ile aynı kurallar, T-051) |
| `src/auth/tokenStore.ts` | Refresh token `expo-secure-store`'da (Android Keystore / iOS Keychain), sadece bu cihaz |
| `src/auth/useSession.ts` | Oturum durumu (`useSignedIn`) ve çıkış |
| `src/auth/consents.ts`, `validation.ts` | KVKK onayları (sürümü web ile aynı) ve form kuralları (web ile aynı) |
| `src/analysis/cvFile.ts` | Yüklemeden önce dosya kontrolü (PDF, 5 MB) |
| `src/analysis/ResultView.tsx`, `format.ts` | Sonuç panosu, geri bildirim, ilan/YouTube kaynak atfı; metinler web ile aynı |
| `src/screens/` | Giriş, kayıt + KVKK onayları, CV yükleme, analiz bekleme (T-061); sonuç, kaynak detayı, geçmiş, profil ve hesap silme (T-062) |
| `src/ui/` | Ortak bileşenler (alan, düğme, onay kutusu, uyarı) ve açık/koyu tema renkleri |
| `src/config.ts` | API adresi, yasal metinlerin sitesi |
| `App.tsx` | Gezinme (React Navigation): oturum yoksa giriş/kayıt, varsa yükleme, analiz, kaynak, geçmiş, profil |

Verileri JSON olarak indirme (KVKK) şimdilik sadece web uygulamasında; profil ekranı oraya yönlendirir.

**CV dosyası:** `expo-document-picker` ile seçilir, uygulamanın geçici önbelleğindeki kopyasıyla gönderilir; uygulama
dosyayı ya da içeriğini saklamaz, okumaz (CLAUDE.md kural 5). Asıl kontrol (sayfa sayısı, şifreli/bozuk PDF) backend'de.

Backend değişince: web'deki `openapi.json` güncellenir (Anıl), burada `npm run gen:api` ve `npm run typecheck`.

## Derleme (EAS Build) — gerekmiyor

Karar #46: uygulama mağazaya çıkmaz, Android emülatöründe Expo ile çalıştırılarak gösterilir; AAB, Expo hesabı ve
`eas init` gerekmez. `eas.json` profilleri (`preview` APK, `production` AAB; API `https://api.cvnebakalim.com`) ileride
mağaza sürümü (v1.1) istenirse diye duruyor.

## Kontroller

```bash
npm run lint         # eslint (eslint-config-expo)
npm run typecheck    # tsc --noEmit
npm audit            # güvenlik raporu G-8: package-lock.json artık var
npx expo-doctor      # Expo SDK ile paket sürümleri uyumlu mu
```

TypeScript bilerek 5.9'da (`openapi-typescript` 7 TypeScript 5 istiyor); `package.json` → `expo.install.exclude` bu yüzden
`typescript` içerir.
