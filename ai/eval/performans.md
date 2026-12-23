# Analiz süresi ve LLM ayarları (T-056)

Hedef (T-056 kabul kriteri): analiz süresi p95 < 120 sn (CPU) / < 30 sn (GPU). Analiz bütçesi 165 sn
(`pipeline/analyze.py`), işçinin sınırı 180 sn.

Ölçüm betiği: `python eval/scripts/llm_olcum.py [--cpu] [--soguk]` (ai/ içinden; veritabanı gerekmez, golden testin
10 sentetik CV'si ve sahte pozisyon verisi). Öneri çağrısının gerçekçi aday sayısıyla ölçümü ayrıca yapıldı (aşağıda).

## Ölçümler (04–05.12.2026, llama3.1:8b Q4_K_M, Ollama 0.40.19)

Geliştirici dizüstü: RTX 4060 8 GB; CPU ölçümünde `num_gpu=0`. Production PC'de ölçülmedi (aşağıdaki "Kalan").

| | GPU | CPU (dizüstü) | CPU (Anıl, #176, gerçek DB) |
|---|---|---|---|
| Analiz (10 CV) ortalama / en çok | 8,4 / 15,3 sn | 62,2 / 78,3 sn | 147,6 sn (1 CV) |
| Çıkarım çağrısı | 5,9 sn | 48,6 sn (en çok 72,6) | 78,5 sn |
| Öneri çağrısı | 2,1 sn | 17,9 sn (sahte veri, 2 aday) | 68 sn → zaman aşımı |

Çıkarım çağrısı (10 CV): girdi 746–891 token, çıktı 214–413 token. CPU'da girdi ~85 token/sn, çıktı **~7 token/sn**:
çıkarım süresinin ~%80'i çıktı üretimi. Model yükleme (dosya önbellekteyken) 3–4 sn.

Öneri çağrısı, gerçekçi veri (5 eksik yetkinlik × 8 aday, sahte kaynaklar): girdi **1903 token**. Model yetkinlik
başına 3 seçim istenince bazen 3, bazen 15 gerekçe yazıyor: 116 token (18 sn) ile **741 token (110 sn)** arası.
Anıl'ın ölçümündeki 68 sn'lik zaman aşımı bununla açıklanıyor.

Öneri çağrısı her CV'de yapılmaz (eksik yetkinliği çıkan 7/10 CV); bu yüzden iki çağrının ortalamaları toplamı analiz
ortalamasını aşar.

## Son kodla ölçüm (23.12.2026)

Aynı betik ve 10 CV, akışlı yanıt ve 110 sn bütçeyle (Ollama 0.40.22, aynı dizüstü). Bütün çağrılar tam bitti.

| | GPU | CPU (`--cpu`) | Hedef p95 (GPU / CPU) |
|---|---|---|---|
| Analiz ortalama / en çok | 6,1 / **9,1 sn** (model yüklüyken, 9 CV) | 48,4 / **69,4 sn** (10 CV) | < 30 / < 120 sn ✓ |
| Çıkarım çağrısı (10) ortalama / en çok | 4,9 / 10,0 sn | 38,1 / 51,0 sn | |
| Öneri çağrısı (7) ortalama / en çok | 1,3 / 2,0 sn | 12,4 / 17,9 sn | |

- GPU'da ilk analiz 65,5 sn sürdü: NER, embedding ve LLM ilk kez belleğe yüklendi; analiz satırına katılmadı (çağrı satırları
  10 CV'nin hepsini içerir; en uzun çıkarım, 10,0 sn, bu yüzden 9,1'den büyüktür). İşçi açılıştan
  sonraki ilk analizinde benzer bir gecikme yaşayabilir.
- Öneri verisi sahtedir (yetkinlik başına 2 aday); gerçek veride bu çağrı CPU'da ~48 sn'dir (aşağıda). Production PC
  daha yavaştır (~5 token/sn); oradaki ölçüm bir sonraki bölümde.
- 10 ölçümde p95 en büyük değerdir. Betik akışlı yanıtta token sayılarını okuyamıyor (0 yazar), süreler doğrudur.

## Production PC ölçümü (23.12.2026, Ataberk)

Prova ortamı (`careerai-staging`, production veritabanının kopyası, `e268c2d`), seçilen 10 sentetik CV, `log_ozeti.py`
çıktısı (Ataberk'in #361 onay notundan):

| | p50 | p95 | En çok | LLM yanıtı |
|---|---|---|---|---|
| Toplam | 105,0 sn | **105,0 sn** (hedef < 120 ✓) | 105,0 sn | |
| Çıkarım | 45,9 sn | 55,0 sn | | 9 tam, 1 yarım |
| Öneri | 55,3 sn | 63,3 sn | | 0 tam, 10 yarım |

Hedef tutuyor, çünkü süreyi bütçe sınırlıyor: her analiz bütçe dolunca bitti. Bedeli öneride: LLM'in o ana kadar
tamamladığı seçimler kullanılır, kalanı kurallı sıralamayla doldurulur. 08.12'deki ~160 sn'ye göre ~55 sn kısa.

## Yapılan değişiklikler

| Değişiklik | Neden | Etki (CPU, dizüstü) |
|---|---|---|
| `keep_alive` 30 dk (`OLLAMA_KEEP_ALIVE`) | Ollama varsayılanı 5 dk: 5 dk'dan seyrek analizde model her seferinde yeniden yüklenir | Yükleme 3–4 sn (diskten soğuk yüklemede daha fazla) |
| `num_ctx` iki çağrıda ortak (`extraction.llm.NUM_CTX` = 8192) | Farklı `num_ctx` modeli her çağrıda yeniden yükletir | Ölçüldü: çıkarım 4096 + öneri 8192 → analiz 62 → 79 sn (+17 sn) |
| `num_ctx` 8192'de kaldı | 5 sayfalık yoğun CV ~6–7 bin token; pencere aşılırsa Ollama sistem prompt'unu sessizce keser | — |
| `num_predict` (çıkarım 1024, öneri 512) | Durmadan üreten yanıt zaman aşımına kadar beklemesin (yarım JSON → v1 / kurallı öneri) | Normal yanıtta etkisiz (en uzun çıkarım 428 token) |
| Öneri: LLM yetkinlik başına **1** seçim + gerekçe (`LLM_PICKS_PER_SKILL`), kalan 2 kaynak kurallı | Çıktı uzunluğu sınırlanır: en fazla 5 gerekçe | Çıktı 116–741 → ~211 token, ~32 sn |
| Öneri: LLM'e yetkinlik başına 5 aday (`CANDIDATES_PER_SKILL`, önce 8) | Girdi kısalır; kurallı sıralamanın ilk 5'i yeterli | Girdi 1903 → 1342 token, 32 → 16 sn |

Öneri çağrısı gerçekçi veride: 65 sn (8 aday, 1 seçim) → **48 sn** (5 aday, 1 seçim); eski ayarla 18–128 sn.

## Çıkarım prompt'undan `years` çıkarıldı (`skill_extraction:v3`)

LLM'in döndürdüğü `years` (deneyim yılı) sonuca, sözleşmeye ve veritabanına girmiyordu; değerlendirme betikleri de
puanlamıyor. Şemadan ve prompt'tan çıkarılınca (10 CV, GPU):

- çıktı 277 → **203 token** ortalama (en çok 413 → 296; **%27 kısa**) → CPU'da analiz başına ~10 sn, en kötü ~16 sn az;
- yetkinlik listesi aynı (208'in 206'sı ortak);
- seviye doğruluğu T-019 taslak altın etiketlerine göre bozulmadı: %38,9 → %40,5 (tahmin edilen seviyelerde %54,9 → %60,5).

05.12.2026'da v3'e geçildi (Burak'ın kararı; v2 dosyası değişmedi, T-044). Gerçek modelle golden test
(`CAREERAI_OLLAMA_TEST=1`) geçti. Yıl artık sadece v1'in metinden okuduğu değerdir.

T-055 değerlendirmesi v3 ile yeniden koşuldu (10.12.2026, bu dal + main: seviye süre kuralı ve ad maskeleme dahil,
50 sentetik CV, GPU): F1 0,88 (v2 ile aynı), seviye doğruluğu %72, 50 CV'nin hepsinde LLM yanıt verdi; çıkarım p50 /
p95 3,5 / 5,2 sn, PDF'ten çıkarım sonuna kadar 4,3 / 6,8 sn. Ayrıntı `ai/eval/report.md` (`burak/degerlendirme-raporu`).
Gerçek modelle golden test artık LLM hata verince düşüyor (önce v1 sonucuyla geçiyordu, Ollama kapalıyken de).

## Akışlı yanıt ve 110 sn bütçe (16.12.2026, go-live #32)

**Sorun:** production'da (prova, 08.12; #291 incelemesi, 15.12) analiz her seferinde ~150–160 sn sürdü: çıkarım LLM'i
90 sn sınırında zaman aşımına düştü, öneri LLM'i de kalan sürede bitemedi; iki adım da kurallı sonuca döndü. Model
GTX 1650'nin 4 GB'ına sığmıyor (33 katmanın 11'i GPU'da), üretim ~5 token/sn (`infra/pc/deploy.md` §8). Zaman aşımında
modelin o ana kadar ürettiği bütün yanıt atılıyordu: 90 sn beklenip hiçbir şey kullanılmıyordu.

**Değişiklik:**

| | Önce | Sonra |
|---|---|---|
| Ollama isteği | `stream: false`, yanıtın tamamı beklenir | `stream: true`; süre dolunca gelen kısmın tamamlanmış öğeleri kullanılır (`extraction.llm.DEADLINE`), yarım öğe atılır; bağlantı kapanınca Ollama üretimi bırakır |
| Analiz bütçesi (`BUDGET_SECONDS`) | 165 sn | **110 sn** (p95 < 120 sn tasarımla sağlanır; işçinin sınırı 180 sn) |
| Çıkarımın payı (`EXTRACT_MAX_SECONDS`) | 90 sn | **55 sn**; öneriye ~45 sn kalır |
| Hiç öğe tamamlanmadıysa | `LLM_TIMEOUT`, v1 / kurallı | aynı |
| Log (`stats`) | — | `extraction_llm_partial`, `recommendation_llm_partial` |

Hesap (production, 24.11 ölçümü): çıkarım prompt'u ~900 token ÷ 82 token/sn ≈ 11 sn, kalan ~40 sn'de ~5 token/sn ile
~200 token üretilir (ortalama tam yanıt 203 token). Prompt işleme ölçülenden yavaşsa yanıt kısalır ama analiz yine
110 sn'de biter. GPU'lu makinede değişiklik yok (yanıt 3–6 sn'de tamamlanıyor).

**Kaliteye etkisi** (50 sentetik CV, `evaluate.py run --llm-timeout`, geliştirme GPU'su, ayrıntı `report.md`):

| Durum | F1 (50 CV) | Doğru / fazla / eksik | Seviye doğruluğu | "unknown" seviye |
|---|---|---|---|---|
| LLM yanıtı tam (akışlı) | **0,90** | 751 / 104 / 72 | %74 | 72 |
| Yanıt 2 sn'de kesildi (~1/3'ü; 50 CV'nin 50'si yarım) | 0,89 | 720 / 76 / 103 | %75 | 74 |
| LLM yanıt veremedi (bugünkü production; v1) | 0,88 | 696 / 57 / 127 | %75 | 98 |

17.12'de seviye kuralı düzeltildi (1 yıldan kısa iş/staj → beginner, `report.md` → "Seviye"): tam yanıtla seviye
%74 → %87 (unknown 72 → 33), LLM yanıt veremediğinde %75 → %88 (unknown 98 → 36); F1 değişmedi
(`results/2026-12-17-seviye-kisa.jsonl`, `-llm-yok.jsonl`). Aynı gün ölçüm günü sabitlenip (gold etiket günü)
kulüp/CTF kayıtları iş sayılmayınca %89 / %91 (`results/2026-12-17-seviye-kulup*.jsonl`).

Taksonomi içi F1 üçünde de 0,94: LLM taksonomi yetkinliklerini tek başına ekleyemez (v1 bulmalı), katkısı taksonomi
dışı adlar ve bilinmeyen seviyelerdir. Yarım yanıt bu katkının çoğunu korur. Öneri tarafında tamamlanan seçimler LLM
gerekçesiyle, kalan yerler kurallı gerekçeyle doldurulur.

**Kalan:** production'da yeniden ölçüm (Ataberk, deploy sonrası `duman_testi.py` ve analiz loglarındaki `total_s`,
`*_llm_partial`; özet tablo `eval/scripts/log_ozeti.py`, aşağıda). Hâlâ yavaşsa sıradaki adımlar: `NUM_CTX` 8192 →
4096 (KV önbelleği ~0,5 GB küçülür, GPU'ya daha çok katman sığar), `OLLAMA_FLASH_ATTENTION=1` +
`OLLAMA_KV_CACHE_TYPE=q8_0` (infra), 4 GB'a sığan daha küçük model (karar #26, yeniden değerlendirme ister).

**Pencere kod değişmeden küçültülebilir (16.12.2026):** işçide `OLLAMA_NUM_CTX=4096` (2048–32768; geçersiz değer yok
sayılır). Çıkarım ve öneri aynı değeri kullanır (`extraction.llm.num_ctx()`), modeli yeniden yükletmez. LLM'e giden CV
metni pencereyle orantılı kısalır (`max_llm_chars()`: 4096'da 16.000 → 6.857 karakter, çıktı payı 1024 token düşülerek),
böylece sistem prompt'u (enjeksiyon koruması) kesilmez; kesilen kısmı v1 sözlüğü yine okur. Kalite etkisi ölçülmedi:
uzun CV'lerde LLM'in gördüğü metin kısalır, 1–2 sayfalık CV'ler (~2–3 bin karakter) etkilenmez. Her analizin logunda
pencere yazar (`stats.num_ctx`); `log_ozeti.py` logda birden çok pencere görürse p50/p95'i pencere başına ayrı verir,
böylece 8192 ve 4096 aynı log dosyasından karşılaştırılır.

## Sonuç önbelleği (kabul kriteri: aynı CV hash + pozisyon)

**Durum (17.12.2026):** #294 ile backend'de (`SqlAnalysisRepository.copy_cached`). Aynı kullanıcı aynı CV'yi aynı
pozisyon için tekrar yüklerse analiz kuyruğa girmez, sonuç kopyalanır ve `POST /analyses` yanıtı `done` döner; kopya
saatlik hakka sayılır, `duration_ms` boş kalır. "Güncel sürüm", işçinin son bitirdiği analizin `model_name` +
`prompt_version`'ıdır.

- **Yedek yol işareti (AI, `burak/onbellek-uyumu`):** LLM bir adımda sonuç üretemezse (hata, zaman aşımı, süre
  kalmadı) o adımın sürümüne `-yedek` eklenir: `skill_extraction:v3-yedek,recommendation:v1`. Böylece LLM'siz
  üretilmiş bir sonuç, tam sonuçlar varken "güncel sürüm" sayılmaz ve kopyalanmaz (#294'teki "bilinen sınır"). Yarım
  yanıt (`*_llm_partial`) işaretlenmez. Not (Anıl'a): işçinin son analizi yedekse "güncel sürüm" o olur ve o an tam
  sonuçlar kopyalanmaz; LLM düzelip bir analiz tam bitince düzelir. İstenirse `copy_cached`'deki güncel sürüm
  sorgusuna `prompt_version NOT LIKE '%-yedek%'` eklenebilir.
- **Logda görünmez:** önbellekten dönen analiz işçiye gitmez, `log_ozeti.py`'nin p50/p95'ine girmez. Süre ölçümü
  sadece gerçekten çalışan analizleri kapsar (go-live #32 için doğru olan da bu).
- **Duman testi:** `duman_testi.py` aynı CV'yi ikinci kez yükleyip kopyanın kuyruğa girmeden geldiğini ve ilk sonuçla
  aynı olduğunu dener (ilan istatistiği boş ortamda `--onbellek-yok`).

İlk tasarım (#294 bunu uyguladı): kontrol yükleme anında backend'de yapılır: aynı kullanıcı, aynı `cv_sha256` + `target_role_id`, durumu `done`, silinmemiş, aynı `model_name` ve
`prompt_version` olan analiz varsa ve pozisyonun ilan istatistiği o analizden sonra yenilenmediyse, kuyruğa iş
koymadan sonuç kopyalanır. Notlar:

- Sadece aynı kullanıcı: başka kullanıcının analizini kopyalamak, CV'nin o kullanıcıya da ait olduğunu varsaymak olur.
- Mevcut yetkinlikler (`analysis_skills.kind = present`) kullanıcı rızasıyla saklanıyor (`docs/veritabani.md`); saklanmamışsa
  önbellekten dönülemez, analiz yeniden çalışır.
- İlan istatistiği her gece yenileniyor; eski analizin `demand_ratio` ve `postings_analyzed` değerleri bayatlar.
  Önbellek ömrü en fazla son istatistik yenilemesine kadar olmalı.

## Kalan

- **Canlı ortamda ölçüm** (prova ölçümü 23.12'de yapıldı, yukarıda; canlı tek analiz T-096'da istemciden 108,3 sn, işçi logunda `total_s` 93,1 sn: çıkarım 55,0, öneri 36,7, ikisi de yarım; #366): akışlı yanıt ve 110 sn bütçe 16.12.2026'da deploy edildi (#293). Analiz
  loglarındaki `total_s` (p95 < 120 sn) ve `*_llm_partial` oranı:

  ```bash
  docker compose -f infra/pc/compose.yml logs --no-color --since 24h worker-ai > ai-log.txt
  python ai/eval/scripts/log_ozeti.py ai-log.txt --since 2026-12-16T18:00
  ```

  Çıktı go-live #32'nin kanıtıdır (adım süreleri, 120 sn üstü analiz sayısı, LLM tam/yarım/zaman aşımı oranları).
  Log dosyası commit'lenmez; satırlarda CV metni yoktur ama kullanıcı sayısı ve zamanlar operasyon verisidir.
