import json
import os

from src.errors import OutputError

INDENT = 2
MISSING_DIRECTORY = "каталог для результата не найден: {}"
WRITE_FAILED = "не удалось записать файл: {}"


def to_text(value):
    return json.dumps(value, ensure_ascii=False, indent=INDENT)


def write(path, value):
    _check_directory(path)
    try:
        with open(path, "w", encoding="utf-8") as stream:
            stream.write(to_text(value) + "\n")
    except OSError as error:
        raise OutputError(WRITE_FAILED.format(error))


def _check_directory(path):
    directory = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(directory):
        raise OutputError(MISSING_DIRECTORY.format(directory))
