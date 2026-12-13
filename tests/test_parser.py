import unittest

from src.errors import ConfigSyntaxError
from src.parser import parse


def kinds(text):
    return [child.data for child in parse(text).children]


class NumberTest(unittest.TestCase):
    def test_single_number(self):
        self.assertEqual(kinds("42"), ["number"])

    def test_several_numbers(self):
        self.assertEqual(kinds("1 2 3"), ["number", "number", "number"])

    def test_number_has_value(self):
        tree = parse("42").children[0]
        self.assertEqual(tree.children[0].value, "42")


class DictionaryTest(unittest.TestCase):
    def test_empty_dictionary(self):
        self.assertEqual(kinds("{ }"), ["dictionary"])

    def test_one_entry(self):
        entries = parse("{ a -> 1. }").children[0].children
        self.assertEqual(len(entries), 1)

    def test_several_entries(self):
        entries = parse("{ a -> 1. b -> 2. }").children[0].children
        self.assertEqual(len(entries), 2)

    def test_nested_dictionaries(self):
        text = "{ a -> { b -> { c -> 1. }. }. }"
        entry = parse(text).children[0].children[0]
        self.assertEqual(entry.children[1].data, "dictionary")

    def test_entry_name_is_kept(self):
        entry = parse("{ host -> 1. }").children[0].children[0]
        self.assertEqual(entry.children[0].value, "host")


class DefinitionTest(unittest.TestCase):
    def test_definition_of_number(self):
        self.assertEqual(kinds("def size := 42"), ["definition"])

    def test_definition_of_dictionary(self):
        self.assertEqual(kinds("def base := { a -> 1. }"), ["definition"])

    def test_name_starting_with_def(self):
        tree = parse("def default := 1").children[0]
        self.assertEqual(tree.children[0].value, "default")

    def test_name_with_underscore_and_digits(self):
        tree = parse("def _a1 := 1").children[0]
        self.assertEqual(tree.children[0].value, "_a1")


class ConstantTest(unittest.TestCase):
    def test_constant_at_top_level(self):
        self.assertEqual(kinds("def a := 1 .(a)."), ["definition", "constant"])

    def test_constant_inside_dictionary(self):
        entry = parse("{ a -> .(b).. }").children[0].children[0]
        self.assertEqual(entry.children[1].data, "constant")

    def test_constant_inside_definition(self):
        tree = parse("def a := .(b).").children[0]
        self.assertEqual(tree.children[1].data, "constant")


class CommentTest(unittest.TestCase):
    def test_line_comment(self):
        self.assertEqual(kinds("* комментарий\n42"), ["number"])

    def test_line_comment_after_value(self):
        self.assertEqual(kinds("42 * комментарий"), ["number"])

    def test_block_comment(self):
        self.assertEqual(kinds("#[ одна\nдве ]#\n42"), ["number"])

    def test_comment_inside_dictionary(self):
        text = "{ a -> 1. * имя\n #[ блок ]# b -> 2. }"
        entries = parse(text).children[0].children
        self.assertEqual(len(entries), 2)

    def test_only_comments(self):
        self.assertEqual(kinds("* всё\n#[ и это ]#"), [])


class SyntaxErrorTest(unittest.TestCase):
    def check(self, text):
        with self.assertRaises(ConfigSyntaxError) as context:
            parse(text)
        return str(context.exception)

    def test_missing_name(self):
        self.assertIn("ожидалось: имя", self.check("def := 1"))

    def test_missing_dot_after_value(self):
        self.assertIn("неожиданный элемент }", self.check("{ a -> 1 }"))

    def test_unknown_character(self):
        self.assertIn("недопустимый символ", self.check("{ a -> ?. }"))

    def test_unfinished_dictionary(self):
        self.assertIn("неожиданный конец текста", self.check("{ a -> 1."))

    def test_unfinished_constant(self):
        self.assertIn("недопустимый символ", self.check(".(a)"))

    def test_error_reports_position(self):
        self.assertIn("строка 1, позиция", self.check("def a 1"))

    def test_error_reports_line(self):
        self.assertIn("строка 3", self.check("def a := 1\n\n{ b -> }"))


if __name__ == "__main__":
    unittest.main()
