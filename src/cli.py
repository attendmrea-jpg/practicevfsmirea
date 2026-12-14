import argparse
import sys

from . import report
from .asmlang import load_source, translate
from .assembler import assemble, join_blocks, write_binary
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
    blocks = assemble(entries)
    if options.test:
        show_representation(entries, blocks)
    size = write_binary(options.output, join_blocks(blocks))
    print("команд в программе: %d" % len(entries))
    print("размер двоичного файла в байтах: %d" % size)
    return 0


def show_representation(entries, blocks):
    print("внутреннее представление программы:")
    for line in report.format_representation(entries):
        print(line)
    print("машинный код программы:")
    for line in report.format_machine_code(entries, blocks):
        print(line)


def main(argv=None):
    parser = build_parser()
    options = parser.parse_args(argv)
    try:
        return options.handler(options)
    except ToolError as error:
        print("ошибка: %s" % error, file=sys.stderr)
        return 1
