"""Команды эмулятора, имитирующие оболочку UNIX."""

import calendar
import datetime
from copy import deepcopy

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


def destination(shell, path):
    """Разбирает путь назначения на родительский каталог и имя."""
    parts = shell.vfs.normalize(path, shell.cwd_parts)
    if not parts:
        raise ShellError(f"{path}: нельзя изменить корень")
    parent = shell.vfs.node_at(parts[:-1])
    if not isinstance(parent, DirNode):
        raise ShellError(f"{path}: Not a directory")
    return parent, parts[-1]


def is_subpath(parent, child):
    """Проверяет, что child лежит внутри parent (или совпадает)."""
    return child[:len(parent)] == parent


def remove_node(shell, parts):
    """Удаляет узел из родительского каталога."""
    parent = shell.vfs.node_at(parts[:-1])
    del parent.children[parts[-1]]


def place(shell, src_parts, src, dst_path, make_copy):
    """Кладёт узел в назначение, перемещая или копируя его."""
    dst_parts = shell.vfs.normalize(dst_path, shell.cwd_parts)
    if dst_parts == src_parts:
        raise ShellError("source and destination are the same")
    if isinstance(src, DirNode) and is_subpath(src_parts, dst_parts):
        raise ShellError("cannot move or copy into itself")
    parent, name = destination(shell, dst_path)
    existing = parent.children.get(name)
    if isinstance(existing, DirNode):
        existing.children[src_parts[-1]] = (
            deepcopy(src) if make_copy else src
        )
    else:
        parent.children[name] = deepcopy(src) if make_copy else src
    if not make_copy:
        remove_node(shell, src_parts)


def cmd_mv(shell, args):
    """Перемещает или переименовывает узел VFS в памяти."""
    if len(args) != TWO:
        raise ShellError("mv: usage: mv SRC DST")
    src_parts, src = shell.resolve(args[0])
    if not src_parts:
        raise ShellError("mv: нельзя переместить корень")
    place(shell, src_parts, src, args[1], make_copy=False)


def extract_flag(args):
    """Отделяет флаг -r от операндов команды cp."""
    recursive = "-r" in args
    paths = [item for item in args if item != "-r"]
    return recursive, paths


def cmd_cp(shell, args):
    """Копирует файл или каталог (с -r) в памяти."""
    recursive, paths = extract_flag(args)
    if len(paths) != TWO:
        raise ShellError("cp: usage: cp [-r] SRC DST")
    src_parts, src = shell.resolve(paths[0])
    if isinstance(src, DirNode) and not recursive:
        raise ShellError(f"cp: {paths[0]}: is a directory (use -r)")
    place(shell, src_parts, src, paths[1], make_copy=True)


COMMANDS = {
    "exit": cmd_exit,
    "pwd": cmd_pwd,
    "who": cmd_who,
    "cal": cmd_cal,
    "ls": cmd_ls,
    "cd": cmd_cd,
    "mv": cmd_mv,
    "cp": cmd_cp,
}