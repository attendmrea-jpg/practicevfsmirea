import xml.etree.ElementTree as etree

from .errors import MachineError

RANGE_SEPARATORS = ("-", ":", "..")


def parse_range(text):
    for separator in RANGE_SEPARATORS:
        if separator in text:
            return split_range(text, separator)
    return single_address(text)


def split_range(text, separator):
    parts = text.split(separator)
    if len(parts) != 2:
        raise MachineError("диапазон записывается как \"начало-конец\"")
    return read_address(parts[0]), read_address(parts[1])


def single_address(text):
    address = read_address(text)
    return address, address


def read_address(text):
    value = text.strip()
    if not value.isdigit():
        raise MachineError("адрес должен быть целым числом: %s" % text)
    return int(value)


def build_tree(cells, first, last):
    root = etree.Element("memory", first=str(first), last=str(last),
                         size=str(len(cells)))
    for address, value in cells:
        etree.SubElement(root, "cell", address=str(address),
                         value=str(value))
    return etree.ElementTree(root)


def write_dump(path, cells, first, last):
    tree = build_tree(cells, first, last)
    etree.indent(tree, space="  ")
    try:
        tree.write(path, encoding="utf-8", xml_declaration=True)
    except OSError as error:
        raise MachineError("файл дампа не записан: %s" % error)
    return path


def format_cells(cells):
    return ["[%d] = %d" % (address, value) for address, value in cells]
