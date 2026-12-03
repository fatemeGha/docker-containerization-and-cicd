"""Queue stored as one name per line.

The HTTP server must call these functions. Tests call them directly,
with a temporary directory, and do not start Docker.
"""

from __future__ import annotations

from pathlib import Path



def join(path: str | Path, name: str) -> int:
    clean_name = name.strip()

    if "\n" in name or "\r" in name:
        raise ValueError("Name cannot contain a newline")

    if not clean_name or len(clean_name) > 40:
        raise ValueError("Name must contain 1 to 40 characters")

    file_path = Path(path)

    existing = file_path.read_text(encoding="utf-8") if file_path.exists() else ""
    names = existing.splitlines()

    with file_path.open("a", encoding="utf-8") as file:
        if existing and not existing.endswith(("\n", "\r")):
            file.write("\n")

        file.write(clean_name + "\n")

    return len(names) + 1


def take(path: str | Path) -> str:
    file_path = Path(path)

    if not file_path.exists():
        raise LookupError("Queue is empty")

    content = file_path.read_text(encoding="utf-8")
    names = content.splitlines()

    if not names or not names[0]:
        raise LookupError("Queue is empty")

    first_name = names[0]
    remaining_names = names[1:]

    file_path.write_text(
        "".join(name + "\n" for name in remaining_names),
        encoding="utf-8"
    )

    return first_name
