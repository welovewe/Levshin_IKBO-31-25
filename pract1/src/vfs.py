"""Виртуальная файловая система, живущая только в памяти."""

import base64
import binascii
import json
from pathlib import Path

from src.errors import ShellError

DIR = "dir"
FILE = "file"


class FileNode:
    """Файл VFS с содержимым в памяти."""

    def __init__(self, data):
        """Сохраняет байты содержимого файла."""
        self.data = data


class DirNode:
    """Каталог VFS с дочерними узлами."""

    def __init__(self):
        """Создаёт пустой каталог."""
        self.children = {}


def check_name(name, path):
    """Проверяет допустимость имени узла VFS."""
    if not name or name in (".", "..") or "/" in name:
        raise ShellError(f"vfs: неверное имя '{path}'")


def read_content(spec, path):
    """Возвращает байты содержимого файла с учётом кодировки."""
    content = spec.get("content", "")
    encoding = spec.get("encoding", "text")
    if not isinstance(content, str):
        raise ShellError(f"vfs: содержимое '{path}' не строка")
    if encoding == "text":
        return content.encode("utf-8")
    if encoding == "base64":
        try:
            return base64.b64decode(content, validate=True)
        except (binascii.Error, ValueError) as err:
            raise ShellError(f"vfs: неверный base64 '{path}'") from err
    raise ShellError(f"vfs: неизвестная кодировка '{path}'")


def build_node(spec, path):
    """Создаёт узел VFS из описания JSON с проверкой формата."""
    if not isinstance(spec, dict):
        raise ShellError(f"vfs: неверный узел '{path}'")
    kind = spec.get("type")
    if kind == DIR:
        node = DirNode()
        children = spec.get("children", {})
        if not isinstance(children, dict):
            raise ShellError(f"vfs: children '{path}' не объект")
        for name, child in children.items():
            check_name(name, path)
            node.children[name] = build_node(child, path + "/" + name)
        return node
    if kind == FILE:
        return FileNode(read_content(spec, path))
    raise ShellError(f"vfs: неизвестный тип узла '{path}'")


class Vfs:
    """Дерево каталогов и файлов, загруженное из JSON в память."""

    def __init__(self, name, root):
        """Сохраняет имя VFS и корневой каталог."""
        self.name = name
        self.root = root

    @classmethod
    def from_spec(cls, spec, name):
        """Строит VFS из описания корня, проверяя его тип."""
        root = build_node(spec, "/")
        if not isinstance(root, DirNode):
            raise ShellError("vfs: корень не каталог")
        return cls(name, root)

    @classmethod
    def load(cls, path):
        """Загружает VFS из JSON-файла, сообщая об ошибках."""
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError as err:
            raise ShellError(f"vfs: не найден файл '{path}'") from err
        try:
            spec = json.loads(text)
        except json.JSONDecodeError as err:
            raise ShellError(f"vfs: неверный JSON: {err}") from err
        if not isinstance(spec, dict):
            raise ShellError("vfs: корневой JSON не объект")
        name = spec.get("name")
        if not isinstance(name, str) or not name:
            name = Path(path).stem
        return cls.from_spec(spec.get("root"), name)

    def normalize(self, path, cwd_parts):
        """Приводит путь к списку компонентов без '.' и '..'."""
        parts = [] if path.startswith("/") else list(cwd_parts)
        for token in path.split("/"):
            if token in ("", "."):
                continue
            if token == "..":
                if parts:
                    parts.pop()
                continue
            parts.append(token)
        return parts

    def node_at(self, parts):
        """Возвращает узел по списку компонентов или сообщает об ошибке."""
        node = self.root
        for name in parts:
            if not isinstance(node, DirNode):
                raise ShellError(f"{name}: Not a directory")
            if name not in node.children:
                raise ShellError(f"{name}: No such file or directory")
            node = node.children[name]
        return node

    def resolve(self, path, cwd_parts):
        """Возвращает пару (компоненты, узел) для пути."""
        parts = self.normalize(path, cwd_parts)
        return parts, self.node_at(parts)

    def motd_text(self):
        """Возвращает текст motd из корня VFS либо None."""
        node = self.root.children.get("motd")
        if isinstance(node, FileNode):
            return node.data.decode("utf-8", errors="replace")
        return None