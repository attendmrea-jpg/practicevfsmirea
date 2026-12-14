#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "== сборка программы копирования массива =="
./run.sh assemble \
    --source tests/programs/copy_array.json \
    --output "$WORK/copy_array.bin"

echo
echo "== исходный массив (адреса 100-107) =="
./run.sh execute \
    --binary "$WORK/copy_array.bin" \
    --dump "$WORK/source.xml" \
    --range 100-107

echo
echo "== копия, полученная командой read_mem (адреса 200-207) =="
./run.sh execute \
    --binary "$WORK/copy_array.bin" \
    --dump "$WORK/copy.xml" \
    --range 200-207

echo
echo "== копия, полученная командой write_mem (адреса 300-307) =="
./run.sh execute \
    --binary "$WORK/copy_array.bin" \
    --dump "$WORK/second.xml" \
    --range 300-307

echo
echo "== файл дампа в формате XML =="
cat "$WORK/copy.xml"

echo
echo "== обращение за пределы памяти данных =="
./run.sh execute --binary "$WORK/copy_array.bin" \
    --dump "$WORK/small.xml" --range 0-7 --memory-size 16 \
    || echo "код возврата: $?"
