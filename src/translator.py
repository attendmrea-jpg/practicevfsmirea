from src.errors import ConfigSemanticError

NUMBER_NODE = "number"
DICTIONARY_NODE = "dictionary"
CONSTANT_NODE = "constant"
DEFINITION_NODE = "definition"
SINGLE_VALUE = 1
NAME_INDEX = 0
VALUE_INDEX = 1
POSITION = "строка {}: "
UNKNOWN_CONSTANT = "неизвестная константа: {}"
DUPLICATE_CONSTANT = "константа уже объявлена: {}"
DUPLICATE_ENTRY = "имя уже есть в словаре: {}"
UNKNOWN_NODE = "неизвестный узел дерева: {}"


def translate(tree):
    constants = {}
    values = []
    for node in tree.children:
        if node.data == DEFINITION_NODE:
            _define(node, constants)
        else:
            values.append(evaluate(node, constants))
    return _document(values)


def evaluate(node, constants):
    if node.data == NUMBER_NODE:
        return int(node.children[NAME_INDEX])
    if node.data == DICTIONARY_NODE:
        return _dictionary(node, constants)
    if node.data == CONSTANT_NODE:
        return _constant(node, constants)
    raise ConfigSemanticError(UNKNOWN_NODE.format(node.data))


def _document(values):
    if len(values) == SINGLE_VALUE:
        return values[NAME_INDEX]
    return values


def _define(node, constants):
    name = node.children[NAME_INDEX]
    if str(name) in constants:
        raise _error(name, DUPLICATE_CONSTANT)
    value = evaluate(node.children[VALUE_INDEX], constants)
    constants[str(name)] = value


def _dictionary(node, constants):
    result = {}
    for entry in node.children:
        name = entry.children[NAME_INDEX]
        if str(name) in result:
            raise _error(name, DUPLICATE_ENTRY)
        result[str(name)] = evaluate(entry.children[VALUE_INDEX], constants)
    return result


def _constant(node, constants):
    name = node.children[NAME_INDEX]
    if str(name) not in constants:
        raise _error(name, UNKNOWN_CONSTANT)
    return constants[str(name)]


def _error(name, template):
    return ConfigSemanticError(
        POSITION.format(name.line) + template.format(name)
    )
