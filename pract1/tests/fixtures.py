"""Общие образцы VFS для тестов."""

from src.vfs import Vfs

SPEC = {
    "type": "dir",
    "children": {
        "motd": {"type": "file", "content": "hello"},
        "home": {
            "type": "dir",
            "children": {
                "user": {
                    "type": "dir",
                    "children": {
                        "notes.txt": {"type": "file", "content": "n"},
                    },
                },
            },
        },
        "bin": {
            "type": "dir",
            "children": {
                "hello": {
                    "type": "file",
                    "encoding": "base64",
                    "content": "aGVsbG8=",
                },
            },
        },
    },
}


def make_vfs(name="test"):
    """Создаёт VFS из общего образца для тестов."""
    return Vfs.from_spec(SPEC, name)