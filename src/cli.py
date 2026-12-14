import argparse
import sys

from . import report
from .asmlang import load_source, translate
from .errors import ToolError

PROGRAM = "uvm"
DESCRIPTION = "Ассемблер и интерпретатор учебной виртуальной машины"


def build_parser():
    parser = argparse.ArgumentParser(prog=PROGRAM,
                                     description=DESCRIPTION)
    commands = parser.add_subparsers(dest="command", required=True)
    add_assemble(commands)
    return parser


def add_assemble(commands):
    parser = commands.add_parser("assemble",
                                 help="собрать программу УВМ")
    parser.add_argument("--source", required=True,
                        help="путь к исходному файлу программы")
    parser.add_argument("--output", required=True,
                        help="путь к двоичному файлу-результату")
    parser.add_argument("--test", action="store_true",
                        help="режим тестирования")
    parser.set_defaults(handler=run_assemble)


def run_assemble(options):
    entries = translate(load_source(options.source))
    if options.test:
        print("внутреннее представление программы:")
        for line in report.format_representation(entries):
            print(line)
    print("команд в программе: %d" % len(entries))
    return 0


def main(argv=None):
    parser = build_parser()
    options = parser.parse_args(argv)
    try:
        return options.handler(options)
    except ToolError as error:
        print("ошибка: %s" % error, file=sys.stderr)
        return 1
