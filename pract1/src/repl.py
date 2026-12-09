"""Диалог с пользователем и выполнение команд эмулятора."""

import sys
from pathlib import Path

from src.commands import COMMANDS
from src.errors import ShellError
from src.parser import parse


class Shell:
    """Состояние эмулятора: VFS, текущий каталог и поток вывода."""

    def __init__(self, vfs=None, out=None):
        """Создаёт состояние с корневым текущим каталогом."""
        self.vfs = vfs
        self.cwd_parts = []
        self.out = out if out is not None else sys.stdout
        self.running = True

    @property
    def cwd(self):
        """Возвращает текущий каталог в виде строки."""
        return "/" + "/".join(self.cwd_parts)

    def prompt(self):
        """Возвращает приглашение с именем VFS и текущим каталогом."""
        name = self.vfs.name if self.vfs else "vfs"
        return f"{name}:{self.cwd}$ "

    def write(self, text):
        """Печатает строку в поток вывода эмулятора."""
        print(text, file=self.out)

    def resolve(self, path):
        """Разрешает путь через VFS либо сообщает об её отсутствии."""
        if self.vfs is None:
            raise ShellError("vfs: не подключена")
        return self.vfs.resolve(path, self.cwd_parts)

    def execute(self, line):
        """Разбирает и выполняет одну строку ввода."""
        parsed = parse(line)
        if parsed is None:
            return
        name, args = parsed
        handler = COMMANDS.get(name)
        if handler is None:
            raise ShellError(f"{name}: command not found")
        handler(self, args)


def run_line(shell, line):
    """Выполняет строку, печатая сообщение при ошибке."""
    try:
        shell.execute(line)
    except ShellError as err:
        shell.write(str(err))


def run_interactive(shell):
    """Читает команды из stdin до exit или конца ввода."""
    while shell.running:
        try:
            line = input(shell.prompt())
        except EOFError:
            break
        run_line(shell, line)


def run_script(shell, path):
    """Выполняет стартовый скрипт, показывая ввод и вывод."""
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError as err:
        raise ShellError(f"script: не найден файл '{path}'") from err
    for line in lines:
        if not shell.running:
            break
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        shell.write(shell.prompt() + line)
        run_line(shell, line)