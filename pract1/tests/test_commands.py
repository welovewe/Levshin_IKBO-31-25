"""Тесты команд эмулятора и обработки ошибок."""

import io
import unittest

from src.repl import Shell, run_line
from tests.fixtures import make_vfs


class CommandTests(unittest.TestCase):
    """Проверяет режимы команд и изменение VFS в памяти."""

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

    def test_cp_file(self):
        """cp копирует файл в памяти."""
        self.run_cmd("cp motd copy")
        self.assertIn("copy", self.run_cmd("ls"))

    def test_cp_dir_without_r(self):
        """cp каталога без -r даёт ошибку."""
        self.assertIn("use -r", self.run_cmd("cp home x"))

    def test_cp_recursive(self):
        """cp -r копирует каталог рекурсивно."""
        self.run_cmd("cp -r home home2")
        self.assertIn("user/", self.run_cmd("ls home2"))

    def test_cp_independent(self):
        """Копия каталога не разделяет состояние с оригиналом."""
        self.run_cmd("cp -r home home2")
        self.run_cmd("cp motd home2/extra")
        self.assertNotIn("extra", self.run_cmd("ls home"))

    def test_mv_rename(self):
        """mv переименовывает файл."""
        self.run_cmd("mv motd m2")
        text = self.run_cmd("ls")
        self.assertIn("m2", text)
        self.assertNotIn("motd", text)

    def test_mv_into_dir(self):
        """mv перемещает файл в существующий каталог."""
        self.run_cmd("mv motd home")
        self.assertIn("motd", self.run_cmd("ls home"))

    def test_mv_arity(self):
        """mv с неверным числом аргументов даёт ошибку."""
        self.assertIn("usage", self.run_cmd("mv a b c"))

    def test_mv_into_itself(self):
        """mv каталога внутрь себя даёт ошибку."""
        self.assertIn("itself", self.run_cmd("mv home home/sub"))

    def test_mv_same(self):
        """mv на тот же путь даёт ошибку."""
        self.assertIn("same", self.run_cmd("mv motd motd"))

    def test_unknown(self):
        """Неизвестная команда даёт command not found."""
        self.assertIn("command not found", self.run_cmd("nope"))

    def test_exit(self):
        """exit останавливает эмулятор."""
        self.run_cmd("exit")
        self.assertFalse(self.shell.running)