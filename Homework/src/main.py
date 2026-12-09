"""Интерфейс командной строки транслятора конфигураций в YAML."""

import argparse
import sys
from pathlib import Path

from lark.exceptions import LarkError

from src.emitter import to_yaml
from src.parser import parse
from src.translator import TranslationError, translate


def build_arg_parser():
    """Создаёт парсер ключей командной строки."""
    parser = argparse.ArgumentParser(
        description=(
            "Транслятор учебного конфигурационного языка в YAML."
        ),
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="путь к файлу с исходной конфигурацией",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="путь к файлу для записи результата в формате YAML",
    )
    return parser


def run(input_path, output_path):
    """Транслирует файл конфигурации в файл YAML."""
    text = Path(input_path).read_text(encoding="utf-8")
    data = translate(parse(text))
    Path(output_path).write_text(to_yaml(data), encoding="utf-8")


def main(argv=None):
    """Точка входа CLI; возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        run(args.input, args.output)
    except (OSError, UnicodeDecodeError, LarkError, TranslationError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())