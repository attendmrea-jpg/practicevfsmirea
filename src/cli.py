import argparse
import sys

from . import report
from .asmlang import load_source, translate
from .assembler import assemble, join_blocks, read_binary, write_binary
from .dump import format_cells, parse_range, write_dump
from .errors import ToolError
from .interpreter import Interpreter
from .memory import DEFAULT_SIZE, CodeMemory, DataMemory

PROGRAM = "uvm"
DESCRIPTION = "Ассемблер и интерпретатор учебной виртуальной машины"


def build_parser():
    parser = argparse.ArgumentParser(prog=PROGRAM,
                                     description=DESCRIPTION)
    commands = parser.add_subparsers(dest="command", required=True)
    add_assemble(commands)
    add_execute(commands)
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


def add_execute(commands):
    parser = commands.add_parser("execute",
                                 help="исполнить программу УВМ")
    parser.add_argument("--binary", required=True,
                        help="путь к двоичному файлу с программой")
    parser.add_argument("--dump", required=True,
                        help="путь к файлу с дампом памяти")
    parser.add_argument("--range", required=True, dest="interval",
                        help="диапазон адресов памяти для дампа")
    parser.add_argument("--memory-size", type=int, default=DEFAULT_SIZE,
                        help="размер памяти данных в ячейках")
    parser.set_defaults(handler=run_execute)


def run_execute(options):
    code = CodeMemory(read_binary(options.binary))
    memory = DataMemory(options.memory_size)
    machine = Interpreter(code, memory)
    executed = machine.run()
    first, last = parse_range(options.interval)
    cells = memory.segment(first, last)
    write_dump(options.dump, cells, first, last)
    print("исполнено команд: %d" % executed)
    print("дамп памяти сохранён в файл: %s" % options.dump)
    print("ячейки диапазона %d-%d:" % (first, last))
    for line in format_cells(cells):
        print(line)
    return 0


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
