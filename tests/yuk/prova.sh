#!/usr/bin/env bash
# Yük testi, gerçek analizle (T-072). Production veri tabanının kopyası prova ortamına (`careerai-staging`) aktarılır,
# api + analiz işçisi (worker-ai) + CV Redis + Ollama açılır, k6 (api.js) aynı ağda çalışır. Sonunda kuyrukta bekleme
# ve işleme süreleri veri tabanından raporlanır, prova ortamı verisiyle silinir. Production'a sadece okumak için
# bağlanır (pg_dump); döküm diske yazılmaz, doğrudan prova veri tabanına akar.
#
#   bash tests/yuk/prova.sh                          # kabul kriteri: 20 kullanıcı, 30 dk
#   VUS=5 SURE=5m bash tests/yuk/prova.sh            # kısa deneme
#   ISCI=2 bash tests/yuk/prova.sh                   # worker-ai eşzamanlılığı (varsayılan 1, production ile aynı)
#   ORTAMI_BIRAK=1 bash tests/yuk/prova.sh           # bitince prova ortamını kaldırma
#
# İmajlar: SHA (varsayılan origin/main) için `ghcr.io/ataberkcakir2/careerai-<servis>:<SHA>` yerelde yoksa GHCR'dan
# indirilir. worker-data AÇILMAZ (açılışta kaçan gece toplamasını başlatıp gerçek sitelerden ilan çeker).
# İstek sınırları kapalı: 20 kullanıcı aynı IP'den gelir ve saatte 5 analiz sınırı ölçülecek kuyruğu boşaltır.
set -euo pipefail

cd "$(dirname "$0")/../.."
export MSYS_NO_PATHCONV=1
ROOT="$PWD"
K6_IMAGE="${K6_IMAGE:-grafana/k6:1.3.0}"
IMAGE_PREFIX="${IMAGE_PREFIX:-ghcr.io/ataberkcakir2/careerai}"
SHA="$(git rev-parse --verify "${SHA:-origin/main}^{commit}")"
SURE="${SURE:-30m}"
VUS="${VUS:-20}"
ISCI="${ISCI:-1}"
CIKTI="tests/yuk/sonuclar/$(date +%Y%m%d-%H%M)-prova-${VUS}vu-${SURE}-isci${ISCI}"
mkdir -p "$CIKTI"

cd infra/pc
[[ -f .env.staging && -f .env.prod ]] || { echo "infra/pc/.env.staging ve .env.prod gerekli" >&2; exit 1; }
prod() { docker compose -p careerai-prod --env-file .env.prod -f compose.yml "$@"; }
# Sonuç klasöründe (git'e girmez): göreli yol: Git Bash yolu (/c/...) compose dosya yolu olarak açılmaz.
OVERRIDE="../../$CIKTI/compose.override.yml"  # compose infra/pc içinden çalışır
cat >"$OVERRIDE" <<YAML
services:
  api:
    environment:
      RATE_LIMIT_ENABLED: "false"
  worker-ai:
    # ai/Dockerfile CMD'si, sadece eşzamanlılık değişir (-n: sağlık kontrolü analysis@<konteyner> adına sorar).
    command: ["celery", "-A", "app.worker.celery_app", "worker", "-Q", "analysis", "--concurrency", "$ISCI",
              "-n", "analysis@%h", "--loglevel", "INFO"]
YAML
prova() { docker compose -p careerai-staging --env-file .env.staging -f compose.yml -f "$OVERRIDE" "$@"; }
# shellcheck disable=SC2016  # değişkenler konteynerin içinde açılmalı
prova_psql() { prova exec -T postgres sh -c 'psql -q -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" "$@"' psql "$@"; }

IZLEYICI=""
# shellcheck disable=SC2329  # trap ile çağrılır
kaldir() {
  [[ -n "$IZLEYICI" ]] && kill "$IZLEYICI" 2>/dev/null
  # Analiz adımlarının süreleri ve LLM hata kodları (sadece sayı/kod; CV metni loglanmaz, ai/pipeline/analyze.py).
  # 160 sn'lik işleme süresi bütçe sınırı mı (LLM zaman aşımı, v1 sonucu) yoksa gerçek LLM süresi mi buradan görülür.
  prova logs --no-color worker-ai 2>/dev/null | grep "analiz tamam" >"../../$CIKTI/analiz-adimlari.log" || true
  [[ -n "${ORTAMI_BIRAK:-}" ]] || { prova down -v >/dev/null 2>&1 && echo "Prova ortamı kapatıldı, verisi silindi."; }
}
trap kaldir EXIT

grep -qx postgres <<<"$(prod ps --status running --services)" || { echo "Production postgres çalışmıyor (döküm alınamaz)" >&2; exit 1; }

echo "İmajlar: $SHA"
for s in api worker-ai; do
  docker image inspect "$IMAGE_PREFIX-$s:$SHA" >/dev/null 2>&1 || docker pull --quiet "$IMAGE_PREFIX-$s:$SHA"
  docker tag "$IMAGE_PREFIX-$s:$SHA" "careerai/$s:staging"
done
docker volume create careerai-ollama-models >/dev/null

echo "Production veri tabanı prova ortamına aktarılıyor"
prova up -d --no-build --wait postgres redis cv-redis ollama
# shellcheck disable=SC2016
prova exec -T postgres sh -c 'dropdb -U "$POSTGRES_USER" --force --if-exists "$POSTGRES_DB" && createdb -U "$POSTGRES_USER" "$POSTGRES_DB"'
# shellcheck disable=SC2016
prod exec -T postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' \
  | prova exec -T postgres sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner --no-privileges --exit-on-error'
pw="$(sed -n 's/^APP_DB_PASSWORD=//p' .env.staging | tail -n 1 | tr -d '\r')"
{ printf '\\set app_pw %s\n' "$pw"; cat app-role.sql; } | prova_psql
unset pw
# Aktarımdan sonra migration: kopya main'in gerisindeyse şema test edilen sürüme getirilir.
url="postgresql+psycopg://$(sed -n 's/^POSTGRES_USER=//p' .env.staging | tr -d '\r'):$(sed -n 's/^POSTGRES_PASSWORD=//p' .env.staging | tr -d '\r')@postgres:5432/$(sed -n 's/^POSTGRES_DB=//p' .env.staging | tr -d '\r')"
DATABASE_URL="$url" prova run --rm --no-deps -e DATABASE_URL api alembic -c app/db/alembic.ini upgrade head
unset url
prova_psql -At -c "select 'aktif ilan', count(*) from job_postings where is_active union all select 'pozisyon', count(*) from roles"

prova up -d --no-build --wait api worker-ai
echo "Ollama ısıtılıyor (deploy.sh warm_ollama ile aynı)"
prova exec -T worker-ai python -c "
import json, os, urllib.request
body = {'model': os.environ['OLLAMA_MODEL'], 'prompt': '', 'options': {'num_ctx': 8192}}
req = urllib.request.Request(os.environ['OLLAMA_URL'] + '/api/generate', json.dumps(body).encode(), {'Content-Type': 'application/json'})
urllib.request.urlopen(req, timeout=300).read()"

BASLANGIC="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
# Docker sanal makinesinin belleği (RAM < %85 kriteri; production da aynı makinede) ve konteynerler, 30 sn'de bir.
( while sleep 30; do
    mem="$(prova exec -T postgres sh -c "awk '/MemTotal/{t=\$2} /MemAvailable/{a=\$2} END{printf \"%.1f\", 100*(t-a)/t}' /proc/meminfo")"
    kuyruk="$(prova exec -T redis sh -c 'redis-cli llen analysis' 2>/dev/null | tr -d '\r')"
    printf '%s\tVM_RAM_%%\t%s\tkuyruk\t%s\n' "$(date +%H:%M:%S)" "$mem" "$kuyruk"
    docker stats --no-stream --format '{{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}' \
      | grep careerai-staging | sed "s/^/$(date +%H:%M:%S)\t/"
  done >"$ROOT/$CIKTI/kaynak.tsv" ) &
IZLEYICI=$!

set +e
docker run --rm -i --network careerai-staging_default \
  -e BASE_URL=http://api:8000 -e VUS="$VUS" -e SURE="$SURE" \
  -e ANALIZ_ARALIK_SN="${ANALIZ_ARALIK_SN:-300}" -e ANALIZ_BEKLEME_SN="${ANALIZ_BEKLEME_SN:-1800}" \
  -v "$ROOT/tests/yuk:/yuk" "$K6_IMAGE" run --quiet --summary-export "/yuk/${CIKTI#tests/yuk/}/ozet.json" /yuk/api.js \
  | tee "$ROOT/$CIKTI/k6.txt"
SONUC=${PIPESTATUS[0]}
set -e

# Kuyrukta bekleme = yüklemeden bitişe geçen süre − işçinin işleme süresi (duration_ms, analysis_runner.py).
prova_psql -F $'\t' -A -c "
with a as (
  select status, error_code, extract(epoch from completed_at - created_at) as toplam, duration_ms / 1000.0 as isleme
  from analyses where created_at >= '$BASLANGIC' and completed_at is not null)
select status, count(*) as adet,
  round(percentile_cont(0.5) within group (order by toplam - isleme)::numeric, 1) as bekleme_med_sn,
  round(percentile_cont(0.95) within group (order by toplam - isleme)::numeric, 1) as bekleme_p95_sn,
  round(max(toplam - isleme)::numeric, 1) as bekleme_max_sn,
  round(percentile_cont(0.5) within group (order by isleme)::numeric, 1) as isleme_med_sn,
  round(percentile_cont(0.95) within group (order by isleme)::numeric, 1) as isleme_p95_sn
from a group by status order by status;" | tee "$ROOT/$CIKTI/kuyruk.tsv"
prova_psql -F $'\t' -A -c "
select coalesce(error_code::text, '-') as hata, count(*) from analyses
where created_at >= '$BASLANGIC' group by 1 order by 2 desc;" | tee -a "$ROOT/$CIKTI/kuyruk.tsv"

echo "Sonuç: $CIKTI (k6 çıkış kodu $SONUC; 99 = eşik aşıldı)"
exit "$SONUC"
