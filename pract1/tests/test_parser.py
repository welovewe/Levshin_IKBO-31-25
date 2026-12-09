"""Тесты разбора строки ввода."""

import unittest

from src.errors import ShellError
from src.parser import parse


class ParseTests(unittest.TestCase):
    """Проверяет выделение команды и аргументов."""

    def test_empty(self):
        """Пустая строка не даёт команды."""
        self.assertIsNone(parse("   "))

    def test_comment(self):
        """Строка-комментарий не даёт команды."""
        self.assertIsNone(parse("# комментарий"))

    def test_command_args(self):
        """Команда и аргументы разделяются по пробелам."""
        self.assertEqual(parse("ls -l /tmp"), ("ls", ["-l", "/tmp"]))

    def test_quotes(self):
        """Кавычки сохраняют пробелы внутри аргумента."""
        self.assertEqual(parse('cp "a b" c'), ("cp", ["a b", "c"]))

    def test_inline_comment(self):
        """Хвостовой комментарий отбрасывается."""
        self.assertEqual(parse("ls # хвост"), ("ls", []))

    def test_bad_quotes(self):
        """Незакрытая кавычка даёт синтаксическую ошибку."""
        with self.assertRaises(ShellError):
            parse('cp "a b')