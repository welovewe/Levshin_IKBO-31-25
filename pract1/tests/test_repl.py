"""Тесты диалога, приглашения, команд и стартовых скриптов."""

import io
import tempfile
import unittest
from pathlib import Path

from src.errors import ShellError
from src.repl import Shell, run_line, run_script
from tests.fixtures import make_vfs


class ReplTests(unittest.TestCase):
    """Проверяет приглашение, команды, ошибки и скрипты."""

    def setUp(self):
        """Создаёт эмулятор с VFS и временный каталог."""
        self.out = io.StringIO()
        self.shell = Shell(make_vfs("demo"), self.out)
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
        self.assertIn("demo", self.shell.prompt())

    def test_ls(self):
        """ls выводит содержимое каталога."""
        run_line(self.shell, "ls")
        self.assertIn("home/", self.out.getvalue())

    def test_cd(self):
        """cd меняет текущий каталог."""
        run_line(self.shell, "cd home")
        self.assertEqual(self.shell.cwd, "/home")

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
        path = self.write_script("pwd\n")
        run_script(self.shell, path)
        text = self.out.getvalue()
        self.assertIn("$ pwd", text)
        self.assertIn("/", text)

    def test_script_comments(self):
        """Комментарии скрипта не выполняются и не показываются."""
        path = self.write_script("# комментарий\npwd\n")
        run_script(self.shell, path)
        self.assertNotIn("# комментарий", self.out.getvalue())

    def test_script_exit_stops(self):
        """exit в скрипте прерывает дальнейшие команды."""
        path = self.write_script("exit\npwd\n")
        run_script(self.shell, path)
        self.assertNotIn("$ pwd", self.out.getvalue())

    def test_script_missing(self):
        """Отсутствующий скрипт даёт ошибку."""
        with self.assertRaises(ShellError):
            run_script(self.shell, self.root / "none.emu")