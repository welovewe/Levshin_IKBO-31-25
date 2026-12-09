"""Точка входа эмулятора языка оболочки ОС."""

import argparse
import sys

from src.errors import ShellError
from src.repl import Shell, run_interactive, run_script
from src.vfs import Vfs


def build_arg_parser():
    """Создаёт парсер параметров командной строки."""
    parser = argparse.ArgumentParser(
        description="Эмулятор оболочки ОС с VFS в памяти.",
    )
    parser.add_argument("--vfs", help="путь к JSON-файлу VFS")
    parser.add_argument("--script", help="путь к стартовому скрипту")
    return parser


def report_params(args):
    """Отладочный вывод всех заданных параметров запуска."""
    for key in ("vfs", "script"):
        value = getattr(args, key)
        if value is not None:
            print(f"[param] {key} = {value}")


def show_motd(shell):
    """Печатает приветствие motd при наличии файла в корне VFS."""
    if shell.vfs is None:
        return
    text = shell.vfs.motd_text()
    if text is not None:
        shell.write(text)


def main(argv=None):
    """Точка входа CLI; возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    report_params(args)
    try:
        vfs = Vfs.load(args.vfs) if args.vfs else None
        shell = Shell(vfs)
        show_motd(shell)
        if args.script:
            run_script(shell, args.script)
        else:
            run_interactive(shell)
    except ShellError as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())