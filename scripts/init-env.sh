#!/usr/bin/env bash
# Create .env from .env.example with random secrets. Never overwrites an existing .env.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -f .env ]]; then
  echo ".env already exists, left untouched"
  exit 0
fi

umask 077
while IFS= read -r line; do
  if [[ "$line" == *=__GENERATED__ ]]; then
    printf '%s=sk-%s\n' "${line%%=*}" "$(openssl rand -hex 24)"
  else
    printf '%s\n' "$line"
  fi
done < .env.example > .env
echo ".env created (mode 600)"
