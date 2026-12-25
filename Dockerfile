FROM python:3.15-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    unzip \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY --from=caddy:2 /usr/bin/caddy /usr/bin/caddy

COPY requirements.txt .
RUN pip install --no-cache-dir --only-binary=granian -r requirements.txt

COPY . .

ARG API_URL=http://localhost:8000
ENV API_URL=${API_URL}

RUN reflex init && reflex export --frontend-only --no-zip --no-ssr

COPY Caddyfile /etc/caddy/Caddyfile

EXPOSE 10000

CMD ["sh", "-c", "caddy start --config /etc/caddy/Caddyfile && exec reflex run --env prod --backend-only --backend-host 127.0.0.1 --backend-port 8000"]