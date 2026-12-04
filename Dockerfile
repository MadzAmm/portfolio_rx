FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    unzip \
    ca-certificates \
    gnupg \
    debian-keyring \
    debian-archive-keyring \
    apt-transport-https \
    && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg \
    && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list \
    && apt-get update && apt-get install -y --no-install-recommends caddy \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN python -c 'import re; txt = open("requirements.txt").read(); txt = re.sub(r"(?:\s*\\\n)?\s*--hash=sha256:[a-f0-9]+", "", txt); open("requirements.txt", "w").write(txt)' && \
    pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

ARG API_URL=http://localhost:8000
ENV API_URL=${API_URL}

RUN reflex init && \
    (reflex export --frontend-only --no-zip || \
    (python -c 'import pathlib, re; v = pathlib.Path(".web/node_modules/@react-router/dev/dist/vite.js"); txt, n = re.subn(r"AbortSignal\.timeout\([^)]+\)", "AbortSignal.timeout(120000)", v.read_text()); v.write_text(txt); rc = pathlib.Path(".web/react-router.config.ts"); rc.write_text(re.sub(r"prerender:\s*true", "prerender: false", rc.read_text())) if n == 0 and rc.exists() else None' && \
    reflex export --frontend-only --no-zip))

RUN printf ':10000 {\n\
    encode gzip\n\
    @backend path /_event* /ping /_upload* /api*\n\
    handle @backend {\n\
        reverse_proxy localhost:8000\n\
    }\n\
    handle {\n\
        root * /app/.web/build/client\n\
        try_files {path} {path}.html /index.html\n\
        file_server\n\
    }\n\
}\n' > /etc/caddy/Caddyfile

EXPOSE 10000

CMD ["sh", "-c", "caddy start --config /etc/caddy/Caddyfile && reflex run --env prod --backend-only --backend-host 127.0.0.1 --backend-port 8000"]