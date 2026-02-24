#!/usr/bin/env sh
set -eu

API_BASE_URL="${API_BASE_URL:-}"

cat > /usr/share/nginx/html/env.js <<EOF
window.__ENV__ = {
  API_BASE_URL: "${API_BASE_URL}",
};
EOF

exec "$@"

