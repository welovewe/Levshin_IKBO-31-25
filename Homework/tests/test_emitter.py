"""Тесты формирования выходного текста YAML."""

import unittest

import yaml

from src.emitter import to_yaml
from src.parser import parse
from src.translator import translate


class EmitterTests(unittest.TestCase):
    """Проверяет сериализацию словаря конфигурации в YAML."""

    def test_simple_mapping(self):
        """Скалярные значения записываются в блочном стиле."""
        data = {"PORT": 80, "NAME": "example.org"}
        expected = "PORT: 80\nNAME: example.org\n"
        self.assertEqual(to_yaml(data), expected)

    def test_unicode_preserved(self):
        """Кириллица не экранируется при сериализации."""
        text = to_yaml({"S": "Это строка"})
        self.assertIn("Это строка", text)

    def test_nested_lists(self):
        """Вложенные массивы дают вложенные списки YAML."""
        data = {"A": [1, [2, ["x", []]], []]}
        loaded = yaml.safe_load(to_yaml(data))
        self.assertEqual(loaded, data)

    def test_empty_mapping(self):
        """Пустая конфигурация записывается как пустой словарь."""
        self.assertEqual(to_yaml({}), "{}\n")

    def test_no_anchors_for_const_copies(self):
        """Ссылки на один массив не создают якоря в YAML."""
        data = translate(parse("A = (0b1); B = $A$;"))
        text = to_yaml(data)
        self.assertNotIn("&id", text)
        self.assertNotIn("*id", text)

    def test_roundtrip(self):
        """Сериализация и чтение обратно сохраняют данные."""
        data = {"N": 5, "S": "s", "A": [1, "x", [2, []]]}
        self.assertEqual(yaml.safe_load(to_yaml(data)), data)