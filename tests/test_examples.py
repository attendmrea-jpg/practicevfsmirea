import json
import os
import unittest

from src.parser import parse
from src.translator import translate
from src.writer import to_text

DATA = os.path.join(os.path.dirname(__file__), "data")


def result_of(name):
    path = os.path.join(DATA, name)
    with open(path, encoding="utf-8") as stream:
        return translate(parse(stream.read()))


class WebServerTest(unittest.TestCase):
    def setUp(self):
        self.value = result_of("webserver.conf")

    def test_constants_are_substituted(self):
        self.assertEqual(self.value["listen"], {"http": 80, "https": 443})

    def test_same_constant_in_several_places(self):
        timeouts = self.value["timeouts"]
        self.assertEqual(timeouts["read"], timeouts["write"])

    def test_dictionary_constant(self):
        self.assertEqual(
            self.value["limits"], {"request_size": 1024, "connections": 512}
        )

    def test_plain_number(self):
        self.assertEqual(self.value["workers"], 4)

    def test_result_is_valid_json(self):
        self.assertEqual(json.loads(to_text(self.value)), self.value)


class SmartHomeTest(unittest.TestCase):
    def setUp(self):
        self.value = result_of("smarthome.conf")

    def test_three_levels_of_nesting(self):
        sensors = self.value["rooms"]["living"]["sensors"]
        self.assertEqual(sensors, {"motion": 1, "window": 2})

    def test_constant_with_nested_dictionary(self):
        self.assertEqual(
            self.value["rooms"]["bedroom"], {"light": 10, "temperature": 22}
        )

    def test_constant_declared_from_other_constants(self):
        bedroom = self.value["rooms"]["bedroom"]
        living = self.value["rooms"]["living"]
        self.assertEqual(bedroom["temperature"], living["temperature"])

    def test_schedule_constant(self):
        self.assertEqual(
            self.value["schedule"], {"morning": 420, "evening": 1260}
        )

    def test_result_is_valid_json(self):
        self.assertEqual(json.loads(to_text(self.value)), self.value)


if __name__ == "__main__":
    unittest.main()
