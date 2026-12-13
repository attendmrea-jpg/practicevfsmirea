import argparse

PROGRAM_INFO = "Транслятор учебного конфигурационного языка в json"
OUTPUT_HELP = "путь к файлу, куда записывается текст на языке json"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=PROGRAM_INFO)
    parser.add_argument("--output", required=True, help=OUTPUT_HELP)
    return parser.parse_args(argv)
