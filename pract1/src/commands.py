"""Команды эмулятора, имитирующие оболочку UNIX."""

import calendar
import datetime

from src.errors import ShellError
from src.vfs import DirNode, FileNode

ONE = 1
TWO = 2
MIN_YEAR = 1
MAX_YEAR = 9999
USER = "user"


def cmd_exit(shell, args):
    """Завершает диалог эмулятора."""
    shell.running = False


def cmd_pwd(shell, args):
    """Печатает текущий каталог."""
    shell.write(shell.cwd)


def cmd_who(shell, args):
    """Печатает имя текущего пользователя."""
    shell.write(USER)


def parse_year(text):
    """Проверяет и возвращает год для календаря."""
    try:
        year = int(text)
    except ValueError as err:
        raise ShellError(f"cal: {text}: неверный год") from err
    if not MIN_YEAR <= year <= MAX_YEAR:
        raise ShellError(f"cal: year {year} out of range")
    return year


def cmd_cal(shell, args):
    """Печатает календарь текущего месяца или заданного года."""
    if not args:
        today = datetime.date.today()
        shell.write(calendar.month(today.year, today.month).rstrip())
        return
    if len(args) > ONE:
        raise ShellError("cal: too many arguments")
    shell.write(calendar.calendar(parse_year(args[0])).rstrip())


def cmd_ls(shell, args):
    """Выводит содержимое каталогов, переданных аргументами."""
    targets = args or ["."]
    for path in targets:
        _, node = shell.resolve(path)
        if isinstance(node, FileNode):
            shell.write(path)
            continue
        if len(targets) >= TWO:
            shell.write(f"{path}:")
        for name in sorted(node.children):
            child = node.children[name]
            suffix = "/" if isinstance(child, DirNode) else ""
            shell.write(name + suffix)


def cmd_cd(shell, args):
    """Меняет текущий каталог; без аргумента переходит в корень."""
    if len(args) > ONE:
        raise ShellError("cd: too many arguments")
    path = args[0] if args else "/"
    parts, node = shell.resolve(path)
    if not isinstance(node, DirNode):
        raise ShellError(f"cd: {path}: Not a directory")
    shell.cwd_parts = parts


COMMANDS = {
    "exit": cmd_exit,
    "pwd": cmd_pwd,
    "who": cmd_who,
    "cal": cmd_cal,
    "ls": cmd_ls,
    "cd": cmd_cd,
}