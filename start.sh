#!/bin/sh
set -eu
cd "$(dirname "$0")"
docker compose up -d --build --wait
url=http://127.0.0.1:8766/
echo "$url"
if command -v open >/dev/null; then open "$url"; elif command -v xdg-open >/dev/null; then xdg-open "$url"; fi
