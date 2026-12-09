"""Точка входа эмулятора языка оболочки ОС."""

from src.repl import Shell, run_interactive


def main(argv=None):
    """Точка входа CLI; возвращает код завершения процесса."""
    shell = Shell()
    run_interactive(shell)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())