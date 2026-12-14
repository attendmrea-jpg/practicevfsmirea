from .isa import INSTRUCTIONS, letters_of


def format_fields(entry):
    pairs = ["%s=%d" % (letter, entry[letter])
             for letter in letters_of(entry)]
    return ", ".join(pairs)


def format_entry(number, entry):
    return "%d. %s: %s" % (number, entry["mnemonic"], format_fields(entry))


def format_representation(entries):
    return [format_entry(number, entry)
            for number, entry in enumerate(entries, start=1)]


def format_bytes(block):
    return ", ".join("0x%02X" % value for value in block)


def format_machine_code(entries, blocks):
    return ["%d. %s: %s" % (number, entry["mnemonic"], format_bytes(block))
            for number, (entry, block)
            in enumerate(zip(entries, blocks), start=1)]


def describe_layout(mnemonic):
    spec = INSTRUCTIONS[mnemonic]
    parts = ["A: биты 0-7"]
    for letter, name, start, stop in spec["fields"]:
        parts.append("%s (%s): биты %d-%d" % (letter, name, start, stop))
    return "%s [%d байт] %s" % (mnemonic, spec["size"], "; ".join(parts))
