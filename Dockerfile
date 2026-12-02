FROM python:3.11-slim

WORKDIR /app

# Instal dependensi sistem (curl, unzip untuk Bun, dan caddy sebagai reverse proxy)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    unzip \
    ca-certificates \
    debian-keyring \
    debian-archive-keyring \
    apt-transport-https \
    && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg \
    && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list \
    && apt-get update && apt-get install -y --no-install-recommends caddy \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Inisialisasi & kompilasi frontend produksi (memakai reflex.lock/ yang ada)
RUN reflex init && reflex export --frontend-only --no-zip

# Konfigurasi Caddy untuk melayani frontend statis + meneruskan API/WebSocket ke backend
RUN printf ':10000 {\n\
    encode gzip\n\
    @backend path /_event* /ping /_upload* /api*\n\
    handle @backend {\n\
        reverse_proxy localhost:8000\n\
    }\n\
    handle {\n\
        root * /app/.web/build/client\n\
        try_files {path} {path}.html /404.html\n\
        file_server\n\
    }\n\
}\n' > /etc/caddy/Caddyfile

EXPOSE 10000

CMD ["sh", "-c", "caddy start --config /etc/caddy/Caddyfile && reflex run --env prod --backend-only --backend-host 127.0.0.1 --backend-port 8000"]