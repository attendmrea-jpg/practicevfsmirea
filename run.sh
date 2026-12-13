#!/bin/sh
cd "$(dirname "$0")" || exit 1
if ! python3 -c "import lark" 2>/dev/null; then
    echo "нужен пакет lark: pip install -r requirements.txt" >&2
    exit 1
fi
exec python3 -m src.main "$@"
