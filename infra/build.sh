#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "==> Building front end (my-app/dist)"
cd "$ROOT/my-app"
npm ci
npm run build

echo "==> Staging Lambda package ($ROOT/infra/build/lambda)"
rm -rf "$ROOT/infra/build/lambda"
mkdir -p "$ROOT/infra/build/lambda"

pip install -r "$ROOT/bankapp_api/requirements-lambda.txt" \
  --target "$ROOT/infra/build/lambda" \
  --platform manylinux2014_aarch64 \
  --python-version 3.12 \
  --only-binary=:all: \
  --upgrade

cp "$ROOT/bankapp_api/main.py" \
   "$ROOT/bankapp_api/service.py" \
   "$ROOT/bankapp_api/repo.py" \
   "$ROOT/bankapp_api/db.py" \
   "$ROOT/bankapp_api/models.py" \
   "$ROOT/bankapp_api/auth.py" \
   "$ROOT/bankapp_api/security.py" \
   "$ROOT/bankapp_api/lambda_handler.py" \
   "$ROOT/infra/build/lambda/"

echo "==> Build complete."
