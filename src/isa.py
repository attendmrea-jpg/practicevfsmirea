from .errors import BinaryError, EncodeError

LOAD_CONST = "load_const"
READ_MEM = "read_mem"
WRITE_MEM = "write_mem"
BINARY_LE = "binary_le"

OPCODE_BITS = (0, 7)

INSTRUCTIONS = {
    LOAD_CONST: {
        "opcode": 80,
        "size": 9,
        "fields": (
            ("B", "value", 8, 39),
            ("C", "dest", 40, 70),
        ),
    },
    READ_MEM: {
        "opcode": 214,
        "size": 10,
        "fields": (
            ("B", "offset", 8, 13),
            ("C", "dest", 14, 44),
            ("D", "pointer", 45, 75),
        ),
    },
    WRITE_MEM: {
        "opcode": 160,
        "size": 9,
        "fields": (
            ("B", "source", 8, 38),
            ("C", "dest", 39, 69),
        ),
    },
    BINARY_LE: {
        "opcode": 22,
        "size": 13,
        "fields": (
            ("B", "right", 8, 38),
            ("C", "result_ptr", 39, 69),
            ("D", "left", 70, 100),
        ),
    },
}

OPCODES = {spec["opcode"]: name for name, spec in INSTRUCTIONS.items()}

LETTERS = ("A", "B", "C", "D")


def field_limit(start, stop):
    return (1 << (stop - start + 1)) - 1


def field_width(start, stop):
    return stop - start + 1


def operand_names(mnemonic):
    spec = INSTRUCTIONS[mnemonic]
    return tuple(name for _, name, _, _ in spec["fields"])


def letters_of(entry):
    return tuple(letter for letter in LETTERS if letter in entry)


def encode(entry):
    spec = INSTRUCTIONS[entry["mnemonic"]]
    word = spec["opcode"]
    for letter, name, start, stop in spec["fields"]:
        word |= check_field(entry, letter, name, start, stop) << start
    return bytes((word >> (8 * index)) & 0xFF
                 for index in range(spec["size"]))


def check_field(entry, letter, name, start, stop):
    value = entry[letter]
    limit = field_limit(start, stop)
    if not 0 <= value <= limit:
        raise EncodeError("поле %s (%s) вне диапазона 0..%d: %d"
                          % (letter, name, limit, value))
    return value


def decode(data, offset):
    mnemonic = read_mnemonic(data, offset)
    spec = INSTRUCTIONS[mnemonic]
    block = data[offset:offset + spec["size"]]
    if len(block) < spec["size"]:
        raise BinaryError("команда по смещению %d обрывается" % offset)
    word = int.from_bytes(block, "little")
    entry = {"mnemonic": mnemonic, "A": spec["opcode"]}
    for letter, name, start, stop in spec["fields"]:
        entry[letter] = (word >> start) & field_limit(start, stop)
    return entry, spec["size"]


def read_mnemonic(data, offset):
    if offset >= len(data):
        raise BinaryError("смещение %d вне двоичного файла" % offset)
    opcode = data[offset]
    mnemonic = OPCODES.get(opcode)
    if mnemonic is None:
        raise BinaryError("неизвестный код операции %d по смещению %d"
                          % (opcode, offset))
    return mnemonic
