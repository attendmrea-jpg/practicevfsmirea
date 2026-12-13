import sys

from src.cli import parse_args
from src.errors import AppError
from src.parser import parse
from src.translator import translate
from src.writer import write

FAILURE_CODE = 1
ERROR_PREFIX = "ошибка: "
SAVED = "результат сохранён: "


def main(argv=None, source=None):
    args = parse_args(argv)
    try:
        text = (source or sys.stdin).read()
        write(args.output, translate(parse(text)))
    except AppError as error:
        print(ERROR_PREFIX + str(error), file=sys.stderr)
        return FAILURE_CODE
    print(SAVED + args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
