"""Команды-заглушки прототипа REPL."""


def cmd_ls(shell, args):
    """Заглушка: печатает имя команды и аргументы."""
    shell.write(" ".join(["ls"] + args))


def cmd_cd(shell, args):
    """Заглушка: печатает имя команды и аргументы."""
    shell.write(" ".join(["cd"] + args))


def cmd_exit(shell, args):
    """Завершает диалог эмулятора."""
    shell.running = False


COMMANDS = {
    "ls": cmd_ls,
    "cd": cmd_cd,
    "exit": cmd_exit,
}