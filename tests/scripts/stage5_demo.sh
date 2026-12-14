#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

for NUMBER in 1 2 3
do
    SOURCE="tests/programs/vector_task_$NUMBER.json"
    echo "== пример $NUMBER =="
    echo "исходный вектор:"
    python3 -c "import json, sys
print(json.load(open(sys.argv[1]))['vector'])" "$SOURCE"
    ./run.sh assemble --source "$SOURCE" \
        --output "$WORK/vector_task_$NUMBER.bin"
    ./run.sh execute \
        --binary "$WORK/vector_task_$NUMBER.bin" \
        --dump "$WORK/vector_task_$NUMBER.xml" \
        --range 100-107
    echo
done

echo "== дамп памяти первого примера =="
cat "$WORK/vector_task_1.xml"
