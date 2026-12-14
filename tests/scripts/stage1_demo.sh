#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "== тесты из спецификации УВМ =="
./run.sh assemble \
    --source tests/programs/spec_tests.json \
    --output "$WORK/spec_tests.bin" \
    --test

echo
echo "== программа без режима тестирования =="
./run.sh assemble \
    --source tests/programs/spec_tests.json \
    --output "$WORK/spec_tests.bin"

echo
echo "== сообщение об ошибке в исходном тексте =="
cat > "$WORK/broken.json" <<'JSON'
{"code": [{"op": "load_const", "value": 85}]}
JSON
./run.sh assemble --source "$WORK/broken.json" \
    --output "$WORK/broken.bin" || echo "код возврата: $?"
