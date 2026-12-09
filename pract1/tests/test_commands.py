"""Тесты основных команд эмулятора и обработки ошибок."""

import io
import unittest

from src.repl import Shell, run_line
from tests.fixtures import make_vfs


class CommandTests(unittest.TestCase):
    """Проверяет режимы основных команд."""

    def setUp(self):
        """Создаёт эмулятор с VFS и буфером вывода."""
        self.out = io.StringIO()
        self.shell = Shell(make_vfs(), self.out)

    def run_cmd(self, line):
        """Выполняет строку и возвращает текст вывода."""
        run_line(self.shell, line)
        return self.out.getvalue()

    def test_pwd(self):
        """pwd печатает текущий каталог."""
        self.assertEqual(self.run_cmd("pwd").strip(), "/")

    def test_who(self):
        """who печатает имя пользователя."""
        self.assertEqual(self.run_cmd("who").strip(), "user")

    def test_cd_and_pwd(self):
        """cd меняет каталог, pwd это подтверждает."""
        self.run_cmd("cd home/user")
        self.assertIn("/home/user", self.run_cmd("pwd"))

    def test_cd_root_default(self):
        """cd без аргумента возвращает в корень."""
        self.run_cmd("cd home")
        self.run_cmd("cd")
        self.assertEqual(self.shell.cwd, "/")

    def test_cd_not_dir(self):
        """cd в файл даёт ошибку."""
        self.assertIn("Not a directory", self.run_cmd("cd motd"))

    def test_cd_too_many(self):
        """cd с лишними аргументами даёт ошибку."""
        self.assertIn("too many", self.run_cmd("cd a b"))

    def test_ls_root(self):
        """ls выводит имена с суффиксом каталогов."""
        text = self.run_cmd("ls")
        self.assertIn("home/", text)
        self.assertIn("motd", text)

    def test_ls_file(self):
        """ls по файлу печатает его путь."""
        self.assertIn("motd", self.run_cmd("ls motd"))

    def test_ls_multi_header(self):
        """ls с несколькими путями печатает заголовки."""
        text = self.run_cmd("ls home bin")
        self.assertIn("home:", text)
        self.assertIn("bin:", text)

    def test_ls_missing(self):
        """ls по несуществующему пути даёт ошибку."""
        self.assertIn("No such file", self.run_cmd("ls nope"))

    def test_cal_year(self):
        """cal с годом печатает календарь года."""
        self.assertIn("2024", self.run_cmd("cal 2024"))

    def test_cal_bad(self):
        """cal с неверным годом даёт ошибку."""
        self.assertIn("неверный год", self.run_cmd("cal abc"))

    def test_cal_range(self):
        """cal с годом вне диапазона даёт ошибку."""
        self.assertIn("out of range", self.run_cmd("cal 0"))

    def test_unknown(self):
        """Неизвестная команда даёт command not found."""
        self.assertIn("command not found", self.run_cmd("nope"))

    def test_exit(self):
        """exit останавливает эмулятор."""
        self.run_cmd("exit")
        self.assertFalse(self.shell.running)