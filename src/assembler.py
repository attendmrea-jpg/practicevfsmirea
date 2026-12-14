from .errors import EncodeError
from .isa import encode


def assemble(entries):
    return [encode(entry) for entry in entries]


def join_blocks(blocks):
    return b"".join(blocks)


def write_binary(path, data):
    try:
        with open(path, "wb") as stream:
            stream.write(data)
    except OSError as error:
        raise EncodeError("двоичный файл не записан: %s" % error)
    return len(data)


def read_binary(path):
    try:
        with open(path, "rb") as stream:
            return stream.read()
    except FileNotFoundError:
        raise EncodeError("двоичный файл не найден: %s" % path)
    except OSError as error:
        raise EncodeError("двоичный файл не прочитан: %s" % error)
