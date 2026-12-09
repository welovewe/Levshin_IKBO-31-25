"""Тесты диалога, приглашения, заглушек и стартовых скриптов."""

import io
import tempfile
import unittest
from pathlib import Path

from src.errors import ShellError
from src.repl import Shell, run_line, run_script


class ReplTests(unittest.TestCase):
    """Проверяет приглашение, заглушки, ошибки и скрипты."""

    def setUp(self):
        """Создаёт эмулятор и временный каталог."""
        self.out = io.StringIO()
        self.shell = Shell(out=self.out)
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def write_script(self, text):
        """Записывает стартовый скрипт и возвращает путь."""
        path = self.root / "s.emu"
        path.write_text(text, encoding="utf-8")
        return path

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

    def test_script_echo(self):
        """Скрипт показывает и ввод, и вывод."""
        path = self.write_script("ls\n")
        run_script(self.shell, path)
        text = self.out.getvalue()
        self.assertIn("$ ls", text)
        self.assertIn("ls", text)

    def test_script_comments(self):
        """Комментарии скрипта не выполняются и не показываются."""
        path = self.write_script("# комментарий\nls\n")
        run_script(self.shell, path)
        self.assertNotIn("# комментарий", self.out.getvalue())

    def test_script_exit_stops(self):
        """exit в скрипте прерывает дальнейшие команды."""
        path = self.write_script("exit\nls\n")
        run_script(self.shell, path)
        self.assertNotIn("$ ls", self.out.getvalue())

    def test_script_missing(self):
        """Отсутствующий скрипт даёт ошибку."""
        with self.assertRaises(ShellError):
            run_script(self.shell, self.root / "none.emu")