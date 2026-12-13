import io
import json
import os
import tempfile
import unittest

from src.errors import OutputError
from src.main import main
from src.writer import to_text, write

CONFIG = "def port := 8080\n{ server -> .(port).. }\n"


def run(text, path):
    return main(["--output", path], io.StringIO(text))


class WriterTest(unittest.TestCase):
    def test_dictionary_becomes_json_object(self):
        self.assertEqual(json.loads(to_text({"a": 1})), {"a": 1})

    def test_number_becomes_json_number(self):
        self.assertEqual(to_text(42), "42")

    def test_text_is_indented(self):
        self.assertIn("\n  ", to_text({"a": 1}))

    def test_missing_directory(self):
        with self.assertRaises(OutputError):
            write(os.path.join("nosuchdir", "result.json"), {})


class MainTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, "result.json")

    def result(self):
        with open(self.path, encoding="utf-8") as stream:
            return json.load(stream)

    def test_success_code(self):
        self.assertEqual(run(CONFIG, self.path), 0)

    def test_input_is_read_from_the_stream(self):
        run(CONFIG, self.path)
        self.assertEqual(self.result(), {"server": 8080})

    def test_file_contains_valid_json(self):
        run("{ a -> { b -> 1. }. }", self.path)
        self.assertEqual(self.result(), {"a": {"b": 1}})

    def test_syntax_error_code(self):
        self.assertEqual(run("{ a -> }", self.path), 1)

    def test_semantic_error_code(self):
        self.assertEqual(run(".(nope).", self.path), 1)

    def test_file_is_not_created_on_error(self):
        run("{ a -> }", self.path)
        self.assertFalse(os.path.exists(self.path))

    def test_empty_input(self):
        run("", self.path)
        self.assertEqual(self.result(), [])


if __name__ == "__main__":
    unittest.main()
