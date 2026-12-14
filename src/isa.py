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
