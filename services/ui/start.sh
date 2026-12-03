#!/bin/sh
set -eu
: "${GATEWAY_UPSTREAM:=gateway:8000}"
: "${API_PUBLIC_BASE:=/api}"
printf '%s' "$GATEWAY_UPSTREAM" | grep -Eq '^[A-Za-z0-9.-]+:[0-9]+$'
printf '%s' "$API_PUBLIC_BASE" | grep -Eq '^/[A-Za-z0-9/_-]*$'
test "$API_PUBLIC_BASE" = /api
printf 'window.SCD_CONFIG = { apiBase: "%s" };\n' "$API_PUBLIC_BASE" > /usr/share/nginx/html/config.js
export GATEWAY_UPSTREAM
envsubst '${GATEWAY_UPSTREAM}' < /etc/nginx/scd.template > /etc/nginx/conf.d/default.conf
test -s /usr/share/nginx/html/index.html
nginx -t
exec nginx -g 'daemon off;'
