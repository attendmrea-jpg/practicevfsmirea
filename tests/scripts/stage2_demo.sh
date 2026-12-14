#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "== машинный код тестов из спецификации УВМ =="
./run.sh assemble \
    --source tests/programs/spec_tests.json \
    --output "$WORK/spec_tests.bin" \
    --test

echo
echo "== содержимое двоичного файла =="
od -An -tx1 "$WORK/spec_tests.bin"

echo
echo "== размер файла по данным операционной системы =="
wc -c < "$WORK/spec_tests.bin"

echo
echo "== проверка выхода значения за размер поля =="
cat > "$WORK/overflow.json" <<'JSON'
{"code": [{"op": "read_mem", "offset": 64, "dest": 1, "pointer": 2}]}
JSON
./run.sh assemble --source "$WORK/overflow.json" \
    --output "$WORK/overflow.bin" || echo "код возврата: $?"
