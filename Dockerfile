# Q-Ready: self-hosted static site on Caddy.
# Caddy is built with Go 1.24+, so when it terminates TLS itself it negotiates
# hybrid X25519MLKEM768 by default. The site passes its own live check.
FROM caddy:2-alpine

LABEL org.opencontainers.image.title="q-ready" \
      org.opencontainers.image.description="Post-quantum cryptography field guide (static site)" \
      org.opencontainers.image.source="https://github.com/erikgraa/q-ready"

# Run unprivileged. The official binary carries cap_net_bind_service, so
# binding :80/:443 still works when SITE_ADDRESS is a real domain.
RUN addgroup -S qready && adduser -S -G qready -H qready \
 && mkdir -p /data /config \
 && chown -R qready:qready /data /config

COPY Caddyfile /etc/caddy/Caddyfile
COPY --chown=qready:qready index.html logo.svg /srv/

USER qready

# :8080 = site over plain HTTP (default, for use behind a reverse proxy)
# :80/:443 = used instead when SITE_ADDRESS is set to a domain (automatic HTTPS)
EXPOSE 8080 80 443
ENV SITE_ADDRESS=":8080"

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8081/healthz || exit 1
