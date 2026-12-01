# 🌐 Nginx Reverse Proxy & ForwardAuth Configuration Guide for Rango

This document provides complete instructions and copy-pasteable configurations for deploying **Rango** behind an **Nginx** reverse proxy or **Nginx Proxy Manager (NPM)**.

---

## 📐 Architecture Overview

Rango runs as a unified Docker container serving both the FastAPI REST backend (`/api`) and the Vue 3 Single Page Application (PWA) on port **8000**.

When placing Rango behind Nginx:
- Nginx handles **TLS/SSL termination** (HTTPS).
- Nginx forwards client IP address, scheme, and host information via HTTP headers (`X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host`).
- Nginx manages **Cache-Control** policies for PWA service worker files (`sw.js`, `manifest.webmanifest`) to ensure immediate client updates without breaking offline storage.
- Optional: Nginx delegates user authentication to a **ForwardAuth** provider (e.g., Authelia, Authentik, or Cloudflare Access).

---

## 1. Standard Nginx Configuration (`nginx.conf`)

Place this configuration in `/etc/nginx/sites-available/rango.conf` (or `/etc/nginx/conf.d/rango.conf`) and symlink it to `/etc/nginx/sites-enabled/`.

```nginx
# Upstream definition pointing to Rango container or backend IP
upstream rango_app {
    server 127.0.0.1:8000; # Replace with container name (e.g., rango:8000) if on the same Docker network
    keepalive 32;
}

# HTTP -> HTTPS Redirection
server {
    listen 80;
    listen [::]:80;
    server_name rango.example.com;

    return 301 https://$host$request_uri;
}

# HTTPS Server Block
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name rango.example.com;

    # SSL Certificate Settings (Let's Encrypt / Certbot)
    ssl_certificate /etc/letsencrypt/live/rango.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/rango.example.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Maximum upload body size (recipe image uploads / imports)
    client_max_body_size 20M;

    # Gzip compression for static assets
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript image/svg+xml;
    gzip_min_length 1000;

    # Main Location Block - Reverse Proxy to Rango
    location / {
        proxy_pass http://rango_app;
        proxy_http_version 1.1;

        # Standard Proxy Headers
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Port $server_port;

        # WebSocket support (for live sync / real-time updates)
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # PWA Service Worker & Manifest (MUST NOT be cached aggressively)
    location ~* /(sw\.js|registerSW\.js|manifest\.webmanifest)$ {
        proxy_pass http://rango_app;
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-Proto $scheme;

        add_header Cache-Control "no-cache, no-store, must-revalidate";
        add_header Pragma "no-cache";
        expires 0;
    }

    # Immutable Static Assets (JS/CSS bundles generated with hashes)
    location /assets/ {
        proxy_pass http://rango_app;
        proxy_set_header Host $http_host;

        add_header Cache-Control "public, max-age=31536000, immutable";
    }
}
```

---

## 2. Nginx Proxy Manager (NPM) Setup Guide

If you use **Nginx Proxy Manager** via a Web GUI:

### Step 1: Add Proxy Host
1. Log in to your Nginx Proxy Manager admin panel.
2. Go to **Hosts** > **Proxy Hosts** > **Add Proxy Host**.
3. **Details Tab**:
   - **Domain Names**: `rango.example.com` (or local domain `rango.local`)
   - **Scheme**: `http`
   - **Forward Hostname / IP**: `rango` (or your NAS internal IP e.g. `192.168.1.100`)
   - **Forward Port**: `8000`
   - **Block Common Exploits**: Checked
   - **Websockets Support**: Checked
4. **SSL Tab**:
   - Request a new SSL Certificate via Let's Encrypt (or select existing).
   - Check **Force SSL** and **HTTP/2 Support**.

### Step 2: Advanced Configuration Snippet
Under the **Advanced** tab of the Proxy Host modal, paste the following snippet to optimize PWA service worker caching and proxy headers:

```nginx
# Increase max body size
client_max_body_size 20M;

# Forward headers required by FastAPI
proxy_set_header X-Forwarded-Proto $scheme;
proxy_set_header X-Forwarded-Host $host;
proxy_set_header X-Forwarded-Port $server_port;

# Prevent PWA Service Worker caching stale versions
location ~* /(sw\.js|registerSW\.js|manifest\.webmanifest)$ {
    proxy_pass http://rango:8000;
    proxy_set_header Host $http_host;
    proxy_set_header X-Forwarded-Proto $scheme;
    add_header Cache-Control "no-cache, no-store, must-revalidate";
    add_header Pragma "no-cache";
    expires 0;
}
```

---

## 3. ForwardAuth Integration (Authelia / Authentik)

Rango is designed to sit behind single sign-on (SSO) ForwardAuth providers.

### Authelia Integration with Nginx

Add the `/authelia` internal authentication subrequest block to your server configuration:

```nginx
server {
    listen 443 ssl http2;
    server_name rango.example.com;

    # Internal Authelia endpoint
    location /authelia {
        internal;
        proxy_pass http://authelia:9091/api/verify;
        proxy_set_header X-Original-URL $scheme://$http_host$request_uri;
        proxy_set_header X-Forwarded-Method $request_method;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $http_host;
        proxy_set_header X-Forwarded-URI $request_uri;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header Content-Length "";
        proxy_pass_request_body off;
    }

    location / {
        # Enforce Authelia ForwardAuth
        set $target_url $scheme://$http_host$request_uri;
        auth_request /authelia;
        auth_request_set $user $upstream_http_remote_user;
        auth_request_set $groups $upstream_http_remote_groups;
        auth_request_set $email $upstream_http_remote_email;

        proxy_set_header Remote-User $user;
        proxy_set_header Remote-Groups $groups;
        proxy_set_header Remote-Email $email;

        # Redirect unauthenticated users to Authelia login portal
        error_page 401 =302 https://auth.example.com/?rd=$target_url;

        proxy_pass http://rango_app;
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### Authentik Integration with Nginx

When using Authentik Outpost, include the generated authentication config:

```nginx
server {
    listen 443 ssl http2;
    server_name rango.example.com;

    # Authentik Outpost ForwardAuth configuration
    include /etc/nginx/default.d/authentik-location.conf;

    location / {
        auth_request /outpost.goauthentik.io/auth/nginx;
        error_page 401 = @goauthentik_proxy_signin;
        auth_request_set $auth_cookie $upstream_http_set_cookie;
        add_header Set-Cookie $auth_cookie;

        auth_request_set $authentik_username $upstream_http_x_authentik_username;
        auth_request_set $authentik_groups $upstream_http_x_authentik_groups;

        proxy_set_header X-Authentik-Username $authentik_username;
        proxy_set_header X-Authentik-Groups $authentik_groups;

        proxy_pass http://rango_app;
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

---

## 4. Docker Compose with Nginx Sidecar Example

If you want to run Nginx as a sidecar container alongside Rango in `docker-compose.yml`:

```yaml
services:
  rango:
    image: rango:latest
    build:
      context: .
      dockerfile: Dockerfile
    container_name: rango
    restart: unless-stopped
    expose:
      - "8000"
    environment:
      - DATABASE_URL=sqlite:////data/rango.db
      # Optional: only needed if accessing the API from a different origin
      # - CORS_ORIGINS=https://rango.example.com
    volumes:
      - ./data:/data

  nginx:
    image: nginx:alpine
    container_name: rango_proxy
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./certs:/etc/letsencrypt:ro
    depends_on:
      - rango
```

> **Note on volume permissions:** The Rango container runs as non-root user `rango` (UID `1000`). Ensure `./data` is writable by UID `1000` (`chown 1000:1000 ./data`).

---

## 🔍 Troubleshooting & Common Issues

| Issue | Cause | Solution |
| :--- | :--- | :--- |
| **PWA updates not applying** | Nginx cached `sw.js` or `manifest.webmanifest`. | Ensure `Cache-Control "no-cache, no-store, must-revalidate"` location block matches `/(sw\.js|registerSW\.js|manifest\.webmanifest)$`. |
| **HTTPS Redirection Loop** | `X-Forwarded-Proto` header is missing or improperly overridden. | Verify `proxy_set_header X-Forwarded-Proto $scheme;` is set in Nginx. |
| **502 Bad Gateway** | Nginx cannot resolve container name or port 8000 is closed. | Check `docker ps` to verify Rango container is healthy and port 8000 is listening. |
| **413 Request Entity Too Large** | Recipe payloads or uploaded assets exceed default 1MB limit. | Add `client_max_body_size 20M;` to your Nginx `server` or `location` block. |
| **SQLite permission denied on `/data`** | Host `./data` directory is owned by `root` while container runs as UID `1000`. | Run `chown -R 1000:1000 ./data` on the host before starting the container. |
