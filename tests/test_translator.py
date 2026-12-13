import unittest

from src.errors import ConfigSemanticError
from src.parser import parse
from src.translator import translate


def value_of(text):
    return translate(parse(text))


class NumberTest(unittest.TestCase):
    def test_number_becomes_integer(self):
        self.assertEqual(value_of("42"), 42)

    def test_zero(self):
        self.assertEqual(value_of("0"), 0)

    def test_long_number(self):
        self.assertEqual(value_of("1234567890"), 1234567890)


class DictionaryTest(unittest.TestCase):
    def test_empty_dictionary(self):
        self.assertEqual(value_of("{ }"), {})

    def test_single_entry(self):
        self.assertEqual(value_of("{ a -> 1. }"), {"a": 1})

    def test_several_entries(self):
        self.assertEqual(
            value_of("{ a -> 1. b -> 2. }"), {"a": 1, "b": 2}
        )

    def test_order_of_entries_is_kept(self):
        self.assertEqual(list(value_of("{ b -> 1. a -> 2. }")), ["b", "a"])

    def test_nested_dictionaries(self):
        text = "{ a -> { b -> { c -> 1. }. }. }"
        self.assertEqual(value_of(text), {"a": {"b": {"c": 1}}})

    def test_dictionary_with_mixed_values(self):
        text = "{ number -> 1. nested -> { a -> 2. }. }"
        self.assertEqual(value_of(text), {"number": 1, "nested": {"a": 2}})


class ConstantTest(unittest.TestCase):
    def test_number_constant(self):
        self.assertEqual(value_of("def size := 42 .(size)."), 42)

    def test_dictionary_constant(self):
        text = "def base := { a -> 1. } .(base)."
        self.assertEqual(value_of(text), {"a": 1})

    def test_constant_inside_dictionary(self):
        text = "def port := 8080 { server -> .(port).. }"
        self.assertEqual(value_of(text), {"server": 8080})

    def test_constant_inside_another_constant(self):
        text = "def one := 1 def pair := { a -> .(one).. } .(pair)."
        self.assertEqual(value_of(text), {"a": 1})

    def test_constant_used_twice(self):
        text = "def one := 1 { a -> .(one).. b -> .(one).. }"
        self.assertEqual(value_of(text), {"a": 1, "b": 1})

    def test_nested_dictionary_constant(self):
        text = (
            "def inner := { b -> 2. } "
            "def outer := { a -> .(inner).. } .(outer)."
        )
        self.assertEqual(value_of(text), {"a": {"b": 2}})

    def test_definitions_do_not_appear_in_result(self):
        self.assertEqual(value_of("def a := 1 2"), 2)


class DocumentTest(unittest.TestCase):
    def test_single_value_is_returned_as_is(self):
        self.assertEqual(value_of("{ a -> 1. }"), {"a": 1})

    def test_several_values_become_a_list(self):
        self.assertEqual(value_of("1 { a -> 2. }"), [1, {"a": 2}])

    def test_text_without_values(self):
        self.assertEqual(value_of("def a := 1"), [])

    def test_comments_only(self):
        self.assertEqual(value_of("* комментарий"), [])


class SemanticErrorTest(unittest.TestCase):
    def check(self, text):
        with self.assertRaises(ConfigSemanticError) as context:
            value_of(text)
        return str(context.exception)

    def test_unknown_constant(self):
        self.assertIn("неизвестная константа: nope", self.check(".(nope)."))

    def test_constant_used_before_definition(self):
        self.assertIn(
            "неизвестная константа: a", self.check(".(a). def a := 1")
        )

    def test_duplicate_constant(self):
        self.assertIn(
            "константа уже объявлена: a", self.check("def a := 1 def a := 2")
        )

    def test_duplicate_entry(self):
        self.assertIn(
            "имя уже есть в словаре: a", self.check("{ a -> 1. a -> 2. }")
        )

    def test_unknown_constant_inside_dictionary(self):
        self.assertIn("неизвестная константа", self.check("{ a -> .(b).. }"))

    def test_error_reports_line(self):
        self.assertIn("строка 2", self.check("def a := 1\n.(b)."))


if __name__ == "__main__":
    unittest.main()
