"""Сериализация конфигурации в текст формата YAML."""

import yaml


def to_yaml(data):
    """Преобразует словарь конфигурации в текст YAML."""
    return yaml.safe_dump(
        data,
        allow_unicode=True,
        default_flow_style=False,
        sort_keys=False,
    )