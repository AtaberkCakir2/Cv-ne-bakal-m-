#!/usr/bin/env bash
# Postgres'in günlük yedeği (T-068): pg_dump → restic (şifreli, PC dışı depo), 7 günlük + 4 haftalık saklama.
# `backup` konteynerinin içinde çalışır; normalde scheduler.sh çağırır. Elle: make backup-now (infra/backup/README.md).
#
# Ayarlar konteyner ortamından gelir (infra/pc/.env.prod):
#   RESTIC_REPOSITORY, RESTIC_PASSWORD (+ deponun kendi değişkenleri; B2 için AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY, compose.yml)
#   PGHOST, PGUSER, PGPASSWORD, PGDATABASE (compose doldurur), BACKUP_TAG (ortam adı)
#
# Döküm diske yazılmaz, doğrudan restic'e akar. pg_dump yarıda kalırsa restic snapshot oluşturmaz
# (--stdin-from-command, restic >= 0.17). CV dosyası ve ham metni veritabanında olmadığı için yedekte de yoktur.
set -euo pipefail

TAG="${BACKUP_TAG:?BACKUP_TAG tanımlı değil}"
STATE_DIR="${STATE_DIR:-/state}"
DUMP_NAME="careerai-$TAG.dump"

: "${RESTIC_REPOSITORY:?RESTIC_REPOSITORY tanımlı değil (infra/pc/.env.prod)}"
: "${RESTIC_PASSWORD:?RESTIC_PASSWORD tanımlı değil (infra/pc/.env.prod)}"

log() { printf '%s %s\n' "$(date '+%F %T')" "$*"; }

# Aynı anda iki yedek çalışmasın (zamanlayıcı + make backup-now).
exec 9>"/tmp/careerai-backup.lock"
flock -n 9 || { echo "Başka bir yedek çalışıyor" >&2; exit 1; }

log "Yedek başlıyor: $TAG"
# --host sabit: konteyner adı her yeniden oluşturmada değişir, saklama kuralı (group-by host) bozulmasın.
restic backup --quiet --host careerai-pc --tag "$TAG" --tag postgres \
  --stdin-filename "$DUMP_NAME" --stdin-from-command -- \
  pg_dump --format=custom --compress=6

log "Eski yedekler temizleniyor (7 günlük + 4 haftalık)"
restic forget --quiet --tag "$TAG" --group-by host,tags --keep-daily 7 --keep-weekly 4 --prune

# deploy.sh'in PC'de bıraktığı dökümler (compose.yml: ~/careerai-yedek → /deploy-dumps). Deploy seyrekleşince
# kendiliğinden silinmezlerdi; silinen hesapların verisi yasal metinlerdeki süreden uzun kalmasın (#214).
if [[ -d /deploy-dumps ]]; then
  find /deploy-dumps -maxdepth 1 -name 'deploy-*.dump' -mmin +$(( ${DUMP_KEEP_DAYS:-7} * 1440 )) -print -delete \
    | sed 's/^/Eski deploy dökümü silindi: /' || log "Deploy dökümleri temizlenemedi"
fi

# Haftada bir depodaki verinin %10'u okunup doğrulanır; bozulma geri yükleme gününe kalmasın.
# Sabit gün yerine son kontrolün tarihine bakılır: PC o gün kapalıysa kontrol atlanmaz, sonraki yedekte yapılır.
mkdir -p "$STATE_DIR"
LAST_CHECK="$(cat "$STATE_DIR/last-check" 2>/dev/null || echo 0)"
if (( $(date +%s) - LAST_CHECK >= 6 * 86400 )); then
  log "Depo kontrolü"
  restic check --read-data-subset=10%
  date +%s > "$STATE_DIR/last-check"
fi

# Zamanlayıcı ve izleme (T-066) bu dosyaya bakar: 26 saatten eskiyse yedek çalışmıyor demektir.
date +%s > "$STATE_DIR/last-success"
log "Yedek tamam: $TAG"
