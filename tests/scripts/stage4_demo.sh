#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "== сборка программы для АЛУ =="
./run.sh assemble \
    --source tests/programs/alu_le.json \
    --output "$WORK/alu_le.bin" \
    --test

echo
echo "== операнды пар (адреса 20-29) =="
./run.sh execute \
    --binary "$WORK/alu_le.bin" \
    --dump "$WORK/operands.xml" \
    --range 20-29

echo
echo "== результаты сравнений (адреса 400-404) =="
./run.sh execute \
    --binary "$WORK/alu_le.bin" \
    --dump "$WORK/results.xml" \
    --range 400-404

echo
echo "== ожидаемые результаты =="
echo "50 <= 70 -> 1"
echo "90 <= 70 -> 0"
echo "70 <= 70 -> 1"
echo "0 <= 0 -> 1"
echo "255 <= 1 -> 0"

echo
echo "== файл дампа в формате XML =="
cat "$WORK/results.xml"
