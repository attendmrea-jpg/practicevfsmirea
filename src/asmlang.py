import json

from .errors import SourceError
from .isa import INSTRUCTIONS, field_limit

CODE_KEYS = ("code", "instructions", "program")
OP_KEY = "op"


def load_source(path):
    try:
        with open(path, encoding="utf-8") as stream:
            return json.load(stream)
    except FileNotFoundError:
        raise SourceError("файл с программой не найден: %s" % path)
    except OSError as error:
        raise SourceError("файл не прочитан: %s" % error)
    except json.JSONDecodeError as error:
        raise SourceError("ошибка разбора JSON: %s" % error)


def extract_code(document):
    if isinstance(document, list):
        return document
    if not isinstance(document, dict):
        raise SourceError("программа должна быть списком или объектом")
    for key in CODE_KEYS:
        body = document.get(key)
        if isinstance(body, list):
            return body
    raise SourceError("не найден список команд (ключ \"code\")")


def translate(document):
    code = extract_code(document)
    return [translate_entry(number, item)
            for number, item in enumerate(code, start=1)]


def translate_entry(number, item):
    if not isinstance(item, dict):
        raise SourceError("команда %d: ожидается объект JSON" % number)
    mnemonic = item.get(OP_KEY)
    if mnemonic is None:
        raise SourceError("команда %d: отсутствует поле \"op\"" % number)
    spec = INSTRUCTIONS.get(mnemonic)
    if spec is None:
        raise SourceError("команда %d: неизвестная операция \"%s\""
                          % (number, mnemonic))
    reject_extra_keys(number, item, spec)
    entry = {"mnemonic": mnemonic, "A": spec["opcode"]}
    for letter, name, start, stop in spec["fields"]:
        entry[letter] = read_operand(number, item, name, start, stop)
    return entry


def reject_extra_keys(number, item, spec):
    allowed = {OP_KEY, "comment"}
    allowed.update(name for _, name, _, _ in spec["fields"])
    unknown = sorted(set(item) - allowed)
    if unknown:
        raise SourceError("команда %d: лишние поля: %s"
                          % (number, ", ".join(unknown)))


def read_operand(number, item, name, start, stop):
    if name not in item:
        raise SourceError("команда %d: отсутствует поле \"%s\""
                          % (number, name))
    value = item[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise SourceError("команда %d: поле \"%s\" должно быть целым"
                          % (number, name))
    limit = field_limit(start, stop)
    if not 0 <= value <= limit:
        raise SourceError("команда %d: поле \"%s\" вне диапазона 0..%d"
                          % (number, name, limit))
    return value
