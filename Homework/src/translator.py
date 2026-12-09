"""Трансляция дерева разбора в словарь с вычислением констант."""

from copy import deepcopy

from lark import Transformer


class TranslationError(Exception):
    """Семантическая ошибка с указанием позиции в исходном тексте."""

    def __init__(self, message, line, column):
        """Формирует сообщение об ошибке с координатами токена."""
        super().__init__(
            f"{message} (строка {line}, столбец {column})"
        )
        self.line = line
        self.column = column


class ConfigTransformer(Transformer):
    """Преобразует дерево разбора в словарь объявленных констант."""

    def __init__(self):
        """Создаёт пустую таблицу констант."""
        super().__init__()
        self._constants = {}

    def number(self, children):
        """Переводит двоичный литерал в целое число."""
        return int(children[0].value[2:], 2)

    def string(self, children):
        """Возвращает содержимое строки без обрамляющих кавычек."""
        return children[0].value[1:-1]

    def array(self, children):
        """Собирает элементы массива в список Python."""
        return list(children)

    def const_ref(self, children):
        """Подставляет копию значения ранее объявленной константы."""
        token = children[0]
        name = token.value
        if name not in self._constants:
            raise TranslationError(
                f"Константа '{name}' не объявлена",
                token.line,
                token.column,
            )
        return deepcopy(self._constants[name])

    def statement(self, children):
        """Запоминает константу и возвращает пару (имя, значение)."""
        token, value = children
        name = token.value
        if name in self._constants:
            raise TranslationError(
                f"Константа '{name}' уже объявлена",
                token.line,
                token.column,
            )
        self._constants[name] = value
        return name, value

    def start(self, children):
        """Собирает все объявления в итоговый словарь."""
        return dict(children)


def translate(tree):
    """Выполняет трансляцию дерева разбора в словарь конфигурации."""
    return ConfigTransformer().transform(tree)