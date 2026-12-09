"""Тесты синтаксического разбора конструкций языка."""

import unittest

from lark.exceptions import LarkError

from src.parser import parse


class ParseValidTests(unittest.TestCase):
    """Проверяет разбор корректных программ."""

    def test_empty_and_whitespace(self):
        """Пустые программы и пробельные символы допустимы."""
        for text in ("", " ", "\r\n\t"):
            with self.subTest(text=text):
                self.assertEqual(parse(text).children, [])

    def test_single_line_comment(self):
        """Однострочный комментарий игнорируется целиком."""
        text = "-- комментарий\nA = 0b1; -- ещё комментарий"
        self.assertEqual(len(parse(text).children), 1)

    def test_multiline_comment(self):
        """Многострочный комментарий игнорируется между токенами."""
        text = "/# начало\nсередина\nконец #/ A = /# внутри #/ 0b1;"
        self.assertEqual(len(parse(text).children), 1)

    def test_numbers(self):
        """Двоичные литералы с 0b и 0B разбираются как числа."""
        for literal in ("0b0", "0B1", "0b101010"):
            with self.subTest(literal=literal):
                tree = parse(f"A = {literal};")
                value = tree.children[0].children[1]
                self.assertEqual(value.data, "number")

    def test_names(self):
        """Имена по шаблону [_A-Z][_a-zA-Z0-9]* допустимы."""
        for name in ("A", "_", "_tmp", "X_9_a"):
            with self.subTest(name=name):
                tree = parse(f"{name} = 0b1;")
                token = tree.children[0].children[0]
                self.assertEqual(token.value, name)

    def test_strings(self):
        """Строки в кавычках, в том числе пустые, допустимы."""
        for literal in ('""', '"Это строка"', '"a--b /# c $D$"'):
            with self.subTest(literal=literal):
                tree = parse(f"S = {literal};")
                value = tree.children[0].children[1]
                self.assertEqual(value.data, "string")

    def test_arrays_and_nesting(self):
        """Массивы, включая пустые и вложенные, разбираются."""
        text = 'B = 0b1; A = ($B$, "s", (0b10, (0b11, "x")), ());'
        tree = parse(text)
        self.assertEqual(len(tree.children), 2)

    def test_const_ref(self):
        """Ссылка $имя$ разбирается как отдельная конструкция."""
        tree = parse("A = 0b1; B = $A$;")
        value = tree.children[1].children[1]
        self.assertEqual(value.data, "const_ref")

    def test_crlf_and_tabs(self):
        """Переводы строк Windows и табуляция допустимы."""
        text = "A\t=\r\n0b1 ;\r\nB = 0b10;\r\n"
        self.assertEqual(len(parse(text).children), 2)


class ParseInvalidTests(unittest.TestCase):
    """Проверяет обнаружение синтаксических ошибок."""

    def test_syntax_errors(self):
        """Некорректные программы отвергаются с ошибкой lark."""
        cases = (
            ("A = 0b1", "нет точки с запятой"),
            ("a = 0b1;", "имя со строчной буквы"),
            ("2A = 0b1;", "имя начинается с цифры"),
            ("A = 10;", "десятичное число запрещено"),
            ("A = 0b2;", "неверная двоичная цифра"),
            ("A = 0b;", "нет цифр после префикса"),
            ('A = "abc;', "строка не закрыта"),
            ("A = (0b1,);", "висячая запятая"),
            ("A = (0b1;", "массив не закрыт"),
            ("A = $B;", "ссылка не закрыта"),
            ("A 0b1;", "нет знака равенства"),
            ("/# не закрыт", "комментарий не закрыт"),
            ("A = ;", "отсутствует значение"),
        )
        for text, reason in cases:
            with self.subTest(reason=reason):
                with self.assertRaises(LarkError):
                    parse(text)