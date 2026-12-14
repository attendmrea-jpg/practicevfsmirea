import os
import tempfile
import unittest
import xml.etree.ElementTree as etree

from src.asmlang import load_source, translate
from src.assembler import assemble, join_blocks
from src.dump import write_dump
from src.interpreter import Interpreter
from src.memory import CodeMemory, DataMemory

PROGRAMS = os.path.join(os.path.dirname(__file__), "programs")

VECTOR_BASE = 100
VECTOR_LENGTH = 8
EXAMPLES = ("vector_task_1", "vector_task_2", "vector_task_3")


def run_program(name):
    document = load_source(os.path.join(PROGRAMS, name + ".json"))
    code = join_blocks(assemble(translate(document)))
    memory = DataMemory(512)
    Interpreter(CodeMemory(code), memory).run()
    return document, memory


def result_vector(memory):
    return [memory.read(VECTOR_BASE + index)
            for index in range(VECTOR_LENGTH)]


class VectorTaskTest(unittest.TestCase):
    def test_examples_match_manual_comparison(self):
        for name in EXAMPLES:
            with self.subTest(program=name):
                document, memory = run_program(name)
                expected = [int(value <= document["number"])
                            for value in document["vector"]]
                self.assertEqual(result_vector(memory), expected)

    def test_vector_length_is_eight(self):
        for name in EXAMPLES:
            with self.subTest(program=name):
                document, _ = run_program(name)
                self.assertEqual(len(document["vector"]), VECTOR_LENGTH)

    def test_number_is_227(self):
        for name in EXAMPLES:
            with self.subTest(program=name):
                document, _ = run_program(name)
                self.assertEqual(document["number"], 227)

    def test_result_replaces_source_vector(self):
        document, memory = run_program("vector_task_1")
        self.assertEqual(document["vector"][2], 300)
        self.assertEqual(memory.read(VECTOR_BASE + 2), 0)

    def test_results_are_only_zero_and_one(self):
        for name in EXAMPLES:
            with self.subTest(program=name):
                _, memory = run_program(name)
                self.assertTrue(set(result_vector(memory)) <= {0, 1})

    def test_number_cell_is_not_changed(self):
        _, memory = run_program("vector_task_1")
        self.assertEqual(memory.read(10), 227)

    def test_pointers_are_not_changed(self):
        _, memory = run_program("vector_task_1")
        pointers = [memory.read(20 + index)
                    for index in range(VECTOR_LENGTH)]
        self.assertEqual(pointers,
                         [VECTOR_BASE + index
                          for index in range(VECTOR_LENGTH)])


class VectorDumpTest(unittest.TestCase):
    def test_dump_matches_task_requirements(self):
        document, memory = run_program("vector_task_1")
        handle, path = tempfile.mkstemp(suffix=".xml")
        os.close(handle)
        try:
            cells = memory.segment(VECTOR_BASE,
                                   VECTOR_BASE + VECTOR_LENGTH - 1)
            write_dump(path, cells, cells[0][0], cells[-1][0])
            root = etree.parse(path).getroot()
            values = [int(cell.get("value"))
                      for cell in root.findall("cell")]
        finally:
            os.remove(path)
        expected = [int(value <= document["number"])
                    for value in document["vector"]]
        self.assertEqual(values, expected)


if __name__ == "__main__":
    unittest.main()
