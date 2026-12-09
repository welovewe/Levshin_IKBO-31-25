"""Синтаксический разбор учебного конфигурационного языка."""

from functools import lru_cache
from pathlib import Path

from lark import Lark

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")


@lru_cache(maxsize=1)
def create_parser():
    """Создаёт и кэширует LALR-парсер библиотеки lark."""
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr")


def parse(text):
    """Разбирает текст конфигурации и возвращает дерево разбора."""
    return create_parser().parse(text)