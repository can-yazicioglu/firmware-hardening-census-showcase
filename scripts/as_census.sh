#!/usr/bin/env bash
# Run a command as the unprivileged "census" user with a clean environment.
# Rule: nothing that touches downloaded third party content runs as root.
set -euo pipefail
if [ "$(id -u)" -ne 0 ]; then exec "$@"; fi
exec runuser -u census -- env -i \
  HOME=/home/census PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 \
  HTTPS_PROXY="${HTTPS_PROXY:-}" NO_PROXY="${NO_PROXY:-}" \
  SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt \
  REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt \
  GIT_TERMINAL_PROMPT=0 GIT_CONFIG_NOSYSTEM=1 \
  "$@"
