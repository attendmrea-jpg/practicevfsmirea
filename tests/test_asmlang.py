import json
import os
import tempfile
import unittest

from src.asmlang import load_source, translate
from src.errors import SourceError

SPEC_FIELDS = [
    {"mnemonic": "load_const", "A": 80, "B": 85, "C": 712},
    {"mnemonic": "read_mem", "A": 214, "B": 27, "C": 1022, "D": 286},
    {"mnemonic": "write_mem", "A": 160, "B": 321, "C": 628},
    {"mnemonic": "binary_le", "A": 22, "B": 559, "C": 425, "D": 912},
]

PROGRAMS = os.path.join(os.path.dirname(__file__), "programs")


def write_source(document):
    handle, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(handle, "w", encoding="utf-8") as stream:
        json.dump(document, stream)
    return path


class SpecProgramTest(unittest.TestCase):
    def test_spec_program_matches_specification(self):
        path = os.path.join(PROGRAMS, "spec_tests.json")
        entries = translate(load_source(path))
        self.assertEqual(entries, SPEC_FIELDS)


class SourceFormatTest(unittest.TestCase):
    def test_plain_list_is_accepted(self):
        entries = translate([{"op": "load_const", "value": 1, "dest": 2}])
        self.assertEqual(entries[0]["B"], 1)
        self.assertEqual(entries[0]["C"], 2)

    def test_comment_field_is_allowed(self):
        entries = translate([{"op": "load_const", "value": 1, "dest": 2,
                              "comment": "подсказка"}])
        self.assertEqual(len(entries), 1)

    def test_instructions_key_is_accepted(self):
        document = {"instructions": [{"op": "write_mem", "source": 1,
                                      "dest": 2}]}
        self.assertEqual(len(translate(document)), 1)


class SourceErrorTest(unittest.TestCase):
    def test_unknown_operation(self):
        with self.assertRaises(SourceError):
            translate([{"op": "jump", "value": 1}])

    def test_missing_operation(self):
        with self.assertRaises(SourceError):
            translate([{"value": 1, "dest": 2}])

    def test_missing_operand(self):
        with self.assertRaises(SourceError):
            translate([{"op": "load_const", "value": 1}])

    def test_extra_operand(self):
        with self.assertRaises(SourceError):
            translate([{"op": "load_const", "value": 1, "dest": 2,
                        "pointer": 3}])

    def test_operand_out_of_range(self):
        with self.assertRaises(SourceError):
            translate([{"op": "read_mem", "offset": 64, "dest": 1,
                        "pointer": 2}])

    def test_operand_must_be_integer(self):
        with self.assertRaises(SourceError):
            translate([{"op": "load_const", "value": "85", "dest": 2}])

    def test_negative_operand(self):
        with self.assertRaises(SourceError):
            translate([{"op": "load_const", "value": -1, "dest": 2}])

    def test_body_must_be_list(self):
        with self.assertRaises(SourceError):
            translate({"code": {"op": "load_const"}})


class LoadSourceTest(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(SourceError):
            load_source(os.path.join(PROGRAMS, "no_such_file.json"))

    def test_broken_json(self):
        handle, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write("{\"code\": [")
        try:
            with self.assertRaises(SourceError):
                load_source(path)
        finally:
            os.remove(path)

    def test_round_trip(self):
        path = write_source([{"op": "load_const", "value": 7, "dest": 8}])
        try:
            self.assertEqual(len(translate(load_source(path))), 1)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
