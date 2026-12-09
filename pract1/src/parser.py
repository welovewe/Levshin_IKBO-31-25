"""Разбор строки ввода на команду и аргументы.

Используется специализированный лексер shell-синтаксиса shlex
из стандартной библиотеки: он делит ввод по пробелам и при этом
понимает кавычки и комментарии, как оболочка UNIX.
"""

import shlex

from src.errors import ShellError


def parse(line):
    """Возвращает пару (команда, аргументы) либо None для пустой строки."""
    try:
        tokens = shlex.split(line, comments=True, posix=True)
    except ValueError as err:
        raise ShellError(f"syntax error: {err}") from err
    if not tokens:
        return None
    return tokens[0], tokens[1:]