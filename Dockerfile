# PQC Playbook: self-hosted static site on Caddy.
# Caddy is built with Go 1.24+, so when it terminates TLS itself it negotiates
# hybrid X25519MLKEM768 by default. The site passes its own live check.
FROM caddy:2-alpine

LABEL org.opencontainers.image.title="pqc-playbook" \
      org.opencontainers.image.description="Post-quantum cryptography field guide (static site)" \
      org.opencontainers.image.source="https://github.com/erikgraa/pqc-playbook"

# Run unprivileged. The official binary carries cap_net_bind_service, so
# binding :80/:443 still works when SITE_ADDRESS is a real domain.
RUN addgroup -S pqc && adduser -S -G pqc -H pqc \
 && mkdir -p /data /config \
 && chown -R pqc:pqc /data /config

COPY Caddyfile /etc/caddy/Caddyfile
COPY --chown=pqc:pqc index.html logo.svg og.png /srv/
COPY --chown=pqc:pqc i18n/ /srv/i18n/

USER pqc

# :8080 = site over plain HTTP (default, for use behind a reverse proxy)
# :80/:443 = used instead when SITE_ADDRESS is set to a domain (automatic HTTPS)
EXPOSE 8080 80 443
ENV SITE_ADDRESS=":8080"

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8081/healthz || exit 1
