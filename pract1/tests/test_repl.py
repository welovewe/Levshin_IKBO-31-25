"""Тесты диалога, приглашения и команд-заглушек."""

import io
import unittest

from src.repl import Shell, run_line


class ReplTests(unittest.TestCase):
    """Проверяет приглашение, заглушки и обработку ошибок."""

    def setUp(self):
        """Создаёт эмулятор с буфером вывода."""
        self.out = io.StringIO()
        self.shell = Shell(out=self.out)

    def test_prompt_has_name(self):
        """Приглашение содержит имя VFS."""
        self.assertIn("vfs", self.shell.prompt())

    def test_stub_ls(self):
        """Заглушка ls печатает имя и аргументы."""
        run_line(self.shell, "ls -l /tmp")
        self.assertEqual(self.out.getvalue().strip(), "ls -l /tmp")

    def test_stub_cd(self):
        """Заглушка cd печатает имя и аргументы."""
        run_line(self.shell, "cd home")
        self.assertEqual(self.out.getvalue().strip(), "cd home")

    def test_unknown(self):
        """Неизвестная команда даёт command not found."""
        run_line(self.shell, "nope")
        self.assertIn("command not found", self.out.getvalue())

    def test_exit(self):
        """exit останавливает эмулятор."""
        run_line(self.shell, "exit")
        self.assertFalse(self.shell.running)