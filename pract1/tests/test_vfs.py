"""Тесты загрузки и навигации VFS."""

import tempfile
import unittest
from pathlib import Path

from src.errors import ShellError
from src.vfs import DirNode, Vfs
from tests.fixtures import make_vfs


class VfsLoadTests(unittest.TestCase):
    """Проверяет загрузку VFS и сообщения об ошибках."""

    def setUp(self):
        """Создаёт временный каталог для файлов VFS."""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def write(self, name, text):
        """Записывает файл VFS и возвращает его путь."""
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_missing_file(self):
        """Отсутствующий файл VFS даёт ошибку."""
        with self.assertRaises(ShellError):
            Vfs.load(self.root / "none.json")

    def test_bad_json(self):
        """Неверный JSON даёт ошибку формата."""
        path = self.write("bad.json", "{ invalid")
        with self.assertRaises(ShellError):
            Vfs.load(path)

    def test_bad_root(self):
        """Корень не-каталог даёт ошибку формата."""
        path = self.write("r.json", '{"root": {"type": "file"}}')
        with self.assertRaises(ShellError):
            Vfs.load(path)

    def test_name_fallback(self):
        """Без имени VFS берётся имя файла."""
        path = self.write("fb.json", '{"root": {"type": "dir"}}')
        self.assertEqual(Vfs.load(path).name, "fb")


class VfsNavTests(unittest.TestCase):
    """Проверяет навигацию и содержимое в памяти."""

    def test_resolve_nested(self):
        """Путь с тремя уровнями разрешается в узел."""
        vfs = make_vfs()
        parts, node = vfs.resolve("/home/user/notes.txt", [])
        self.assertEqual(parts, ["home", "user", "notes.txt"])
        self.assertEqual(node.data, b"n")

    def test_dotdot(self):
        """Переход .. поднимается на уровень выше."""
        vfs = make_vfs()
        parts, _ = vfs.resolve("/home/user/..", [])
        self.assertEqual(parts, ["home"])

    def test_missing(self):
        """Несуществующий путь даёт ошибку."""
        vfs = make_vfs()
        with self.assertRaises(ShellError):
            vfs.resolve("/nope", [])

    def test_base64(self):
        """Двоичные данные декодируются из base64."""
        vfs = make_vfs()
        _, node = vfs.resolve("/bin/hello", [])
        self.assertEqual(node.data, b"hello")

    def test_motd(self):
        """motd читается из корня VFS."""
        self.assertEqual(make_vfs().motd_text(), "hello")

    def test_root_is_dir(self):
        """Корень VFS является каталогом."""
        self.assertIsInstance(make_vfs().root, DirNode)