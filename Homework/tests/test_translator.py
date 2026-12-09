"""Тесты вычисления констант и построения словаря конфигурации."""

import unittest

from src.parser import parse
from src.translator import TranslationError, translate


def translate_text(text):
    """Разбирает и транслирует текст конфигурации в словарь."""
    return translate(parse(text))


class TranslateValuesTests(unittest.TestCase):
    """Проверяет вычисление значений всех видов."""

    def test_number_to_decimal(self):
        """Двоичные литералы переводятся в десятичные числа."""
        cases = (
            ("0b0", 0),
            ("0B1", 1),
            ("0b1010", 10),
            ("0b11111111", 255),
        )
        for literal, expected in cases:
            with self.subTest(literal=literal):
                data = translate_text(f"A = {literal};")
                self.assertEqual(data["A"], expected)

    def test_string_content(self):
        """Строка сохраняет содержимое без кавычек."""
        data = translate_text('S = "Это строка"; E = "";')
        self.assertEqual(data["S"], "Это строка")
        self.assertEqual(data["E"], "")

    def test_array_values(self):
        """Массив превращается в список, пустой массив допустим."""
        data = translate_text('A = (0b1, "s", 0B11); E = ();')
        self.assertEqual(data["A"], [1, "s", 3])
        self.assertEqual(data["E"], [])

    def test_nested_arrays(self):
        """Вложенные массивы дают вложенные списки."""
        data = translate_text('A = (0b1, (0b10, ("x", ())), ());')
        self.assertEqual(data["A"], [1, [2, ["x", []]], []])

    def test_const_ref_values(self):
        """Ссылки подставляют числа, строки и массивы."""
        text = (
            'N = 0b101; S = "s"; A = (0b1, "x"); '
            "B = $N$; C = $S$; D = $A$; E = ($N$, $A$);"
        )
        data = translate_text(text)
        self.assertEqual(data["B"], 5)
        self.assertEqual(data["C"], "s")
        self.assertEqual(data["D"], [1, "x"])
        self.assertEqual(data["E"], [5, [1, "x"]])

    def test_const_ref_deep_copy(self):
        """Каждая ссылка получает независимую копию массива."""
        data = translate_text("A = (0b1); B = $A$; C = $A$;")
        self.assertEqual(data["B"], data["C"])
        self.assertIsNot(data["B"], data["C"])
        self.assertIsNot(data["A"], data["B"])

    def test_order_preserved(self):
        """Порядок объявлений сохраняется в словаре."""
        data = translate_text("B = 0b1; A = 0b10; C = 0b11;")
        self.assertEqual(list(data), ["B", "A", "C"])

    def test_empty_program(self):
        """Пустая программа даёт пустой словарь."""
        self.assertEqual(translate_text("-- только комментарий"), {})


class TranslateErrorTests(unittest.TestCase):
    """Проверяет семантические ошибки трансляции."""

    def test_undefined_const(self):
        """Ссылка на необъявленную константу запрещена."""
        with self.assertRaises(TranslationError):
            translate_text("A = $B$;")

    def test_forward_ref(self):
        """Ссылка вперёд на будущую константу запрещена."""
        with self.assertRaises(TranslationError):
            translate_text("A = $B$; B = 0b1;")

    def test_self_ref(self):
        """Константа не может ссылаться на саму себя."""
        with self.assertRaises(TranslationError):
            translate_text("A = $A$;")

    def test_duplicate_declaration(self):
        """Повторное объявление константы запрещено."""
        with self.assertRaises(TranslationError):
            translate_text("A = 0b1; A = 0b10;")

    def test_error_position(self):
        """Ошибка содержит номер строки и столбца."""
        with self.assertRaises(TranslationError) as ctx:
            translate_text("A = 0b1;\nB = $X$;")
        self.assertEqual(ctx.exception.line, 2)