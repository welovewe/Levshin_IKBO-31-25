"""Сквозные тесты интерфейса командной строки."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from src.main import main


class CliTests(unittest.TestCase):
    """Проверяет работу CLI на временных файлах."""

    def setUp(self):
        """Создаёт временный каталог для файлов теста."""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def write_input(self, text):
        """Записывает исходную конфигурацию во временный файл."""
        path = self.root / "input.cfg"
        path.write_text(text, encoding="utf-8")
        return path

    def run_main(self, source):
        """Запускает CLI и возвращает код, путь вывода и stderr."""
        output = self.root / "out.yaml"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = main(["-i", str(source), "-o", str(output)])
        return code, output, stderr.getvalue()

    def test_success(self):
        """Корректная конфигурация транслируется в YAML-файл."""
        source = self.write_input(
            'PORT = 0b1010000; HOSTS = ("a", "b"); P = $PORT$;'
        )
        code, output, _ = self.run_main(source)
        self.assertEqual(code, 0)
        expected = "PORT: 80\nHOSTS:\n- a\n- b\nP: 80\n"
        self.assertEqual(
            output.read_text(encoding="utf-8"), expected
        )

    def test_syntax_error(self):
        """Синтаксическая ошибка даёт код 1 и сообщение."""
        source = self.write_input("A = 10;")
        code, _, message = self.run_main(source)
        self.assertEqual(code, 1)
        self.assertIn("Ошибка", message)

    def test_semantic_error(self):
        """Необъявленная константа даёт код 1 и сообщение."""
        source = self.write_input("A = $B$;")
        code, _, message = self.run_main(source)
        self.assertEqual(code, 1)
        self.assertIn("не объявлена", message)

    def test_missing_input_file(self):
        """Отсутствующий входной файл даёт код 1."""
        code, _, message = self.run_main(self.root / "none.cfg")
        self.assertEqual(code, 1)
        self.assertIn("Ошибка", message)

    def test_missing_keys(self):
        """Без обязательных ключей CLI завершается с кодом 2."""
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as ctx:
                main([])
        self.assertEqual(ctx.exception.code, 2)