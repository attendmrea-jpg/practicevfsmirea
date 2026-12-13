import os

from lark import Lark
from lark.exceptions import UnexpectedCharacters, UnexpectedInput

from src.errors import ConfigSyntaxError

GRAMMAR_FILE = "grammar.lark"
START_RULE = "start"
PARSER_KIND = "lalr"
POSITION = "строка {}, позиция {}: "
UNKNOWN_CHARACTER = "недопустимый символ {}"
UNEXPECTED_TOKEN = "неожиданный элемент {}"
UNEXPECTED_END = "неожиданный конец текста"
END_TOKEN = "$END"
EXPECTED = ", ожидалось: {}"
EXPECTED_LIMIT = 5
_parser = None


def parser():
    global _parser
    if _parser is None:
        _parser = Lark(
            _grammar_text(),
            parser=PARSER_KIND,
            start=START_RULE,
            propagate_positions=True,
        )
    return _parser


def parse(text):
    try:
        return parser().parse(text)
    except UnexpectedInput as error:
        raise ConfigSyntaxError(_message(error))


def _grammar_text():
    path = os.path.join(os.path.dirname(__file__), GRAMMAR_FILE)
    with open(path, encoding="utf-8") as stream:
        return stream.read()


def _message(error):
    place = POSITION.format(error.line, error.column)
    if isinstance(error, UnexpectedCharacters):
        return place + UNKNOWN_CHARACTER.format(_quoted(error))
    return place + _found(error) + _expected(error)


def _found(error):
    if error.token.type == END_TOKEN:
        return UNEXPECTED_END
    return UNEXPECTED_TOKEN.format(error.token)


def _quoted(error):
    return repr(error.char)


def _expected(error):
    names = sorted(_readable(name) for name in error.expected)
    if not names:
        return ""
    return EXPECTED.format(", ".join(names[:EXPECTED_LIMIT]))


READABLE = {
    "NAME": "имя",
    "NUMBER": "число",
    "_LBRACE": "{",
    "_RBRACE": "}",
    "_DOT": ".",
    "_CONST_OPEN": ".(",
    "_CONST_CLOSE": ").",
    "_ARROW": "->",
    "_ASSIGN": ":=",
    "_DEF": "def",
    "$END": "конец текста",
}


def _readable(name):
    return READABLE.get(name, name)
