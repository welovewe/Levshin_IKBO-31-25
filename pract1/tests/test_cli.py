"""Сквозные тесты параметров командной строки и загрузки VFS."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from src.main import main


class CliTests(unittest.TestCase):
    """Проверяет запуск с параметрами и коды завершения."""

    def setUp(self):
        """Создаёт временный каталог для файлов."""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def run_main(self, argv):
        """Запускает CLI и возвращает код, stdout и stderr."""
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out):
            with contextlib.redirect_stderr(err):
                code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def write(self, name, text):
        """Записывает временный файл и возвращает путь."""
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_script_success(self):
        """Запуск со скриптом завершается успешно."""
        path = self.write("s.emu", "ls\nexit\n")
        code, out, _ = self.run_main(["--script", str(path)])
        self.assertEqual(code, 0)
        self.assertIn("ls", out)

    def test_param_debug(self):
        """Заданные параметры выводятся при запуске."""
        path = self.write("s.emu", "exit\n")
        _, out, _ = self.run_main(["--script", str(path)])
        self.assertIn("[param] script =", out)

    def test_vfs_param_debug(self):
        """Параметр vfs выводится отладочно."""
        path = self.write("s.emu", "exit\n")
        _, out, _ = self.run_main(
            ["--vfs", "some.json", "--script", str(path)]
        )
        self.assertIn("[param] vfs = some.json", out)

    def test_missing_script(self):
        """Отсутствующий скрипт даёт код 1."""
        code, _, _ = self.run_main(
            ["--script", str(self.root / "n.emu")]
        )
        self.assertEqual(code, 1)

    def test_missing_vfs(self):
        """Отсутствующий VFS даёт код 1 и сообщение."""
        code, _, err = self.run_main(
            ["--vfs", str(self.root / "n.json")]
        )
        self.assertEqual(code, 1)
        self.assertIn("vfs", err)

    def test_broken_vfs(self):
        """Неверный JSON VFS даёт код 1."""
        path = self.write("bad.json", "{ invalid")
        code, _, err = self.run_main(["--vfs", str(path)])
        self.assertEqual(code, 1)
        self.assertIn("vfs", err)

    def test_motd_printed(self):
        """motd из корня VFS печатается при старте."""
        vfs = self.write(
            "m.json",
            '{"root": {"type": "dir", "children": '
            '{"motd": {"type": "file", "content": "hi"}}}}',
        )
        script = self.write("s.emu", "exit\n")
        _, out, _ = self.run_main(
            ["--vfs", str(vfs), "--script", str(script)]
        )
        self.assertIn("hi", out)