# Yük testi (T-072)

Kabul kriteri (`docs/gorevler/ataberk.md`): 20 eşzamanlı kullanıcı, 30 dk; API p95 < 300 ms (analiz hariç), hata oranı < %1, RAM < %85; kuyruk birikme süresi ölçülür, worker sayısı buna göre ayarlanır.

## Çalıştırma (Git Bash, repo kökü)

```bash
make down                                   # geliştirme ortamı aynı portları kullanır
bash tests/yuk/calistir.sh                  # 20 kullanıcı, 30 dk
SURE=3m bash tests/yuk/calistir.sh          # kısa deneme
```

`calistir.sh` E2E ortamını (`tests/e2e/ortam.sh`, ayrı compose projesi `careerai-e2e`) **istek sınırı kapalı** kurar, k6'yı (`grafana/k6:1.3.0`) aynı Docker ağında çalıştırır, 30 sn'de bir `docker stats` kaydeder ve ortamı kaldırır. Sonuçlar `tests/yuk/sonuclar/<tarih>/` altında (`k6.txt`, `ozet.json`, `kaynak.tsv`; git'e girmez). Production'a dokunmaz.

Ayarlar ortam değişkeniyle: `VUS` (20), `SURE` (30m), `ANALIZ_ARALIK_SN` (bir kullanıcının iki analizi arası, 300), `ORTAMI_BIRAK=1` (bitince ortamı kaldırma).

## Senaryolar (`api.js`)

| Senaryo | Ne yapar | Eşik |
|---|---|---|
| `gezinme` | Her sanal kullanıcı giriş yapar (10 dk'da bir yeniden), pozisyonlar → pozisyonun yetkinlikleri → bir yetkinliğin kaynakları → profil → analiz geçmişi; 1–3 sn ara | `tip:api` p95 < 300 ms, hata < %1 |
| `analiz` | Aynı kullanıcılar ~5 dk'da bir sahte CV (anonim, çalışma anında üretilen PDF) yükler, `GET /analyses/{id}` ile bitmesini bekler | Hata < %1; süre `analiz_suresi`'nde |

Analiz yüklemesine `503 + Retry-After` gelirse hata sayılmaz, `analiz_kuyruk_dolu` sayacına yazılır: API bekleyen CV sayısını sınırlar (`analysis_queue_limit = 8`, karar #9 gereği CV'ler bellekte bekler).

## Sonuçlar

### 18.11.2026: API (analiz işçisi örnek sonuç döndürür)

Ortam: production PC'si (i7-9750H, Docker'a 19,5 GB), **production aynı anda açıktı**. E2E ortamı `ENVIRONMENT=test`: analiz işçisi gerçek AI yerine sözleşme örneğini yazar (T-057 henüz yok). Bu yüzden ölçüm API, veritabanı ve kuyruk altyapısı içindir; analiz süresi gerçek değildir.

| Ölçüt | Sonuç | Hedef |
|---|---|---|
| Süre / kullanıcı | 30 dk, 20 eşzamanlı | 30 dk, 20 |
| İstek | 69.589 (37,8/sn) | — |
| API p95 (analiz hariç) | **49,5 ms** (p99 102 ms, en yüksek 2,2 sn) | < 300 ms ✓ |
| Hata oranı | **%0** (0 / 69.589) | < %1 ✓ |
| Analiz | 240 yükleme, 240 bitti, kuyruk dolu 0; yükleme → sonuç p95 5,8 sn | — |
| RAM (Docker VM, production dahil) | en yüksek **%14,7** | < %85 ✓ |
| En yoğun konteyner | api CPU en yüksek ~%106 (tek uvicorn süreci, ~1 çekirdek); bellek 116 MB | — |

Yorum: API bu yükte rahat. api tek süreç çalıştığı için CPU'su bir çekirdeğe dayanıyor; kullanıcı sayısı artarsa ilk adım uvicorn işçi sayısını artırmak (Anıl, `backend/Dockerfile`).

### 08.12.2026: gerçek analizle (prova ortamı, production kopyası)

Ortam: `bash tests/yuk/prova.sh` (aşağıda). Prova ortamı (`careerai-staging`) production veri tabanının kopyasıyla (8.056 ilan, 1.804 kaynak), api + worker-ai (03bb8cf, `ataberk/worker-ai` #231 compose'u) + CV Redis + Ollama (llama3.1:8b, GTX 1650: model %64 CPU / %36 GPU). Production aynı anda açıktı. Sahte CV tek sayfalık, çalışma anında üretilen anonim metin. İki tur, worker-ai eşzamanlılığı 1 ve 2:

| Ölçüt | İşçi 1 | İşçi 2 | Hedef |
|---|---|---|---|
| API p95 (analiz hariç) | **80,5 ms** | **88,0 ms** | < 300 ms ✓ |
| API hata oranı | %0 (0 / 84.116) | %0 (0 / 84.060) | < %1 ✓ |
| RAM (Docker VM, production dahil) | en yüksek **%34,3** | en yüksek **%37,3** | < %85 ✓ |
| Biten analiz (30 dk + bekleme) | 11 | 22 | — |
| Kuyruk dolu (503) | 270 | 342 | beklenen (aşağıda) |
| Kuyrukta bekleme: medyan / p95 / en çok | 748 / 1.461 / 1.538 sn | 478 / 642 / 783 sn | ölçüldü |
| İşleme süresi (`duration_ms`) | 160 sn (hepsi) | 160 sn (hepsi) | go-live #32: p95 < 120 sn ✗ |
| worker-ai bellek / CPU en çok | 0,85 GB / %99 | 1,57 GB / %210 | sınır 3 GB |
| Ollama bellek / CPU en çok | — / %627 | 3,5 GB / %633 | sınır 8 GB |

Bekleme = `completed_at − created_at − duration_ms` (veri tabanından, `kuyruk.tsv`). Yükleme → sonuç (k6 `analiz_suresi`) işçi 2'de medyan 10 dk 40 sn, en çok 15 dk 45 sn.

**İşleme süresi neden hep 160 sn:** zincirin süre bütçesi 165 sn (`ai/pipeline/analyze.py`, işçi sınırı 180 sn). Tek analizde, yük yokken ve model ısınmışken adımlar (T-091 provası, `syn-004.pdf`): yetkinlik çıkarımı LLM'i **90 sn sınırında zaman aşımı** (`extraction_llm_error: LLM_TIMEOUT`, v1 sözlük sonucu kullanıldı), öneri LLM'i 57,8 sn'de bitti, toplam 148,8 sn (yükleme → sonuç 158,8 sn). Yani production donanımında v2 çıkarım hiç tamamlanmıyor; analiz yine `done` olur ama LLM çıkarımı yerine sözlük sonucuyla. İşçi 2'de iki analiz Ollama'yı paylaşır (`OLLAMA_NUM_PARALLEL=1`): süre yine bütçede kesildiği için işlenen analiz iki katına çıktı, ama öneri LLM'i de büyük olasılıkla zaman aşımına düşüp kurallı sıralamaya döndü (bu turda adım logları kaydedilmedi; `prova.sh` artık `analiz-adimlari.log`'a yazıyor). Bu, Burak'ın LLM bütçesi işidir (go-live #32).

**Karar: worker-ai eşzamanlılığı 1 kalır** (`ai/Dockerfile` CMD, production compose). 2, kuyruğu yarıya indirir ama Ollama tek istek işlediği için tek çalışan LLM adımını (öneri) da bozar; RAM her ikisinde de rahat. Gerçek kullanımda (beta, sunum) yük bu testin çok altında: 20 kullanıcının 5 dk'da bir CV yüklemesi saatte 240 analiz demek, sistemin kapasitesi saatte ~22 (işçi 1). LLM süresi düzeltildikten sonra bu tur tekrarlanıp yeniden bakılır.

**Kuyruk dolu davranışı:** `analysis_queue_limit = 8` dolunca API `503 + Retry-After` döner (beklenen). Ancak her reddedilen yükleme veri tabanına `failed / INTERNAL` satırı olarak yazılıyor (`backend/app/services/analyses.py` `create`: satır önce eklenir, kuyruk dolarsa `mark_failed(INTERNAL)`). Sonuç: kullanıcının geçmişinde "başarısız" analizler görünür ve `AnalizHatalari` uyarısı (son 1 saatte hata > %20) kuyruk dolduğunda yanlış alarm verir. Anıl'a iletilecek (kuyruk doluysa satır eklenmesin veya silinsin).

**Betikte bulunan hata (düzeltildi):** ilk turda k6 `http_req_failed{tip:analiz}` %38,9 çıktı: sonucu yoklayan döngü oturum başlığını bir kez alıyordu, kuyrukta 15 dk'dan uzun bekleyen analizlerde access token süresi dolup `GET /analyses/{id}` 401 döndü (2.636 istek; 8 analizin sonucu görülemedi). Döngü artık her yoklamada `yetki()` çağırır; ikinci turda analiz hata oranı %0. Veri tabanı ölçümleri (bekleme, işleme) bu hatadan etkilenmedi.

## Gerçek analizle çalıştırma (`prova.sh`)

```bash
bash tests/yuk/prova.sh                     # 20 kullanıcı, 30 dk, worker-ai eşzamanlılığı 1
ISCI=2 bash tests/yuk/prova.sh              # eşzamanlılık 2
VUS=3 SURE=5m bash tests/yuk/prova.sh       # kısa deneme
```

Gerekenler: production açık (veri tabanı dökümü buradan okunur, diske yazılmaz), `infra/pc/.env.staging`, worker-ai imajı (`ghcr.io/…/careerai-worker-ai:<SHA>`; #231 birleşene kadar compose'da worker-ai yok, betik `ataberk/worker-ai` dalında çalıştırılır). Production'a sadece okumak için bağlanır. worker-data açılmaz (açılışta kaçan gece toplamasını başlatıp gerçek sitelere istek atar). İstek sınırları kapalı. Sonuçlar `tests/yuk/sonuclar/<tarih>-prova-…/`: `k6.txt`, `ozet.json`, `kaynak.tsv` (30 sn'de bir VM RAM, kuyruk uzunluğu, `docker stats`), `kuyruk.tsv` (veri tabanından bekleme ve işleme süreleri), `analiz-adimlari.log` (adım süreleri ve LLM hata kodları; CV metni yok). Bitince prova ortamı verisiyle silinir (`ORTAMI_BIRAK=1` ile kalır).
