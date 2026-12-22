# syntax=docker/dockerfile:1
# Web arayüzü imajı (karar #42: app.cvnebakalim.com, PC'den tünelle sunulur). infra/pc/compose.yml'deki `web` servisi.
# Bağlam web/ klasörü (Anıl'ın kodu değişmez), Dockerfile altyapıda:  docker build -f infra/pc/web/Dockerfile web
# Bağlamdan çıkarılanlar yanındaki Dockerfile.dockerignore'da (kökteki .dockerignore web/'i tamamen dışarıda bırakır).

# 1) Derleme. Node sürümü Pages'teki tanıtım/yasal sayfalarla aynı (infra/landing/README.md, NODE_VERSION=22).
FROM node:22-alpine AS build
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
# Vite adresi derlemede JS'e gömer (web/src/config.ts). Web servisi sadece production'da açık (tunnel profili).
ARG VITE_API_URL=https://api.cvnebakalim.com
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

# 2) Sunum: root olmayan nginx (8080), sadece statik dosyalar. CV bu konteynere hiç gelmez (tarayıcı doğrudan api'ye yükler).
FROM nginxinc/nginx-unprivileged:1.29-alpine
# Taban imajdaki Alpine paketlerinin güvenlik yamaları (backend/ ve scraper/Dockerfile'daki apt-get upgrade gibi, G-4).
# İmaj USER 101 (nginx) ile gelir; güncelleme root ister, sonra aynı kullanıcıya dönülür.
USER root
RUN apk upgrade --no-cache
USER nginx
COPY <<'EOF' /etc/nginx/conf.d/default.conf
server {
    listen 8080;
    server_name _;
    root /usr/share/nginx/html;
    server_tokens off;

    # Cloudflare HTTPS'i kendisi açar; temel başlıklar burada da verilir (api'deki gibi, infra/guvenlik.md).
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    # İçerik Güvenlik Politikası (go-live #12): sayfa sadece kendi dosyalarını yükler ve sadece api'ye bağlanır; satır
    # içi betik yok (tema betiği web/public/tema.js, #309). Değer 20.12.2026'da yerelde denenen başlıkla aynı
    # (docs/go-live.md #12). connect-src, derlemedeki VITE_API_URL ile aynı olmalı. `location /` kendi add_header'larını
    # tanımladığı için miras almaz, orada tekrar edilir; /assets/ altındaki JS/CSS dosyaları için gerekmez.
    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://api.cvnebakalim.com; form-action 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'" always;
    # Kamera, mikrofon ve konum kullanılmıyor; api'deki Cloudflare kuralıyla aynı değer (infra/guvenlik.md). ZAP
    # baseline (22.12.2026, docs/guvenlik-raporu.md) bu başlığın eksikliğini düşük riskli bulgu olarak verdi.
    add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;

    # Vite'ın adı içerik hash'li dosyaları: değişmez, uzun önbellek.
    location /assets/ {
        add_header Cache-Control "public, max-age=31536000, immutable" always;
        add_header X-Content-Type-Options "nosniff" always;
        try_files $uri =404;
    }

    # Tek sayfa uygulaması: bilinmeyen yollar (ör. /sifre-sifirla, /gecmis) index.html'e düşer, yönlendirmeyi
    # React Router yapar. index.html önbelleğe alınmaz ki yeni sürüm hemen gelsin.
    location / {
        add_header Cache-Control "no-cache" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-Frame-Options "DENY" always;
        add_header Referrer-Policy "strict-origin-when-cross-origin" always;
        add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://api.cvnebakalim.com; form-action 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'" always;
        add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
        try_files $uri $uri/ /index.html;
    }
}
EOF
COPY --from=build /src/dist /usr/share/nginx/html

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:8080/ || exit 1
