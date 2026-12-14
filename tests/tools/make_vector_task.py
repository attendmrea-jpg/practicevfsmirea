import argparse
import json
import sys

VECTOR_BASE = 100
POINTER_BASE = 20
NUMBER_CELL = 10
VECTOR_LENGTH = 8


def build_program(name, vector, number):
    code = [{"op": "load_const", "value": number, "dest": NUMBER_CELL,
             "comment": "число, с которым сравнивается вектор"}]
    code.extend(load_vector(vector))
    code.extend(load_pointers(len(vector)))
    code.extend(compare_vector(vector, number))
    return {"name": name, "vector": list(vector), "number": number,
            "code": code}


def load_vector(vector):
    return [{"op": "load_const", "value": value,
             "dest": VECTOR_BASE + index,
             "comment": "элемент вектора %d" % index}
            for index, value in enumerate(vector)]


def load_pointers(length):
    return [{"op": "load_const", "value": VECTOR_BASE + index,
             "dest": POINTER_BASE + index,
             "comment": "адрес результата для элемента %d" % index}
            for index in range(length)]


def compare_vector(vector, number):
    return [{"op": "binary_le", "left": VECTOR_BASE + index,
             "right": NUMBER_CELL, "result_ptr": POINTER_BASE + index,
             "comment": "%d <= %d" % (value, number)}
            for index, value in enumerate(vector)]


def parse_vector(text):
    values = [part.strip() for part in text.split(",")]
    if len(values) != VECTOR_LENGTH:
        raise SystemExit("вектор должен содержать %d чисел"
                         % VECTOR_LENGTH)
    return [read_number(value) for value in values]


def read_number(text):
    if not text.isdigit():
        raise SystemExit("ожидается целое неотрицательное число: %s"
                         % text)
    return int(text)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Генератор программ для тестовой задачи")
    parser.add_argument("--vector", required=True,
                        help="восемь чисел через запятую")
    parser.add_argument("--number", required=True,
                        help="число для сравнения")
    parser.add_argument("--name", default="vector_task",
                        help="имя программы")
    parser.add_argument("--output", required=True,
                        help="путь к файлу программы")
    options = parser.parse_args(argv)
    program = build_program(options.name, parse_vector(options.vector),
                            read_number(options.number))
    text = json.dumps(program, ensure_ascii=False, indent=2)
    with open(options.output, "w", encoding="utf-8") as stream:
        stream.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
