
"""Queue stored as one name per line."""

from __future__ import annotations

import fcntl
import os
import tempfile
from pathlib import Path


def join(path: str | Path, name: str) -> int:
    clean_name = name.strip()

    if "\n" in name or "\r" in name:
        raise ValueError("Name cannot contain a newline")

    if not clean_name or len(clean_name) > 40:
        raise ValueError("Name must contain 1 to 40 characters")

    file_path = Path(path)
    lock_path = file_path.parent / "queue.lock"

    with lock_path.open("a") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)

        try:
            existing = (
                file_path.read_text(encoding="utf-8")
                if file_path.exists()
                else ""
            )
            names = existing.splitlines()

            with file_path.open("a", encoding="utf-8") as file:
                if existing and not existing.endswith(("\n", "\r")):
                    file.write("\n")

                file.write(clean_name + "\n")

            return len(names) + 1

        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


def take(path: str | Path) -> str:
    file_path = Path(path)
    lock_path = file_path.parent / "queue.lock"

    with lock_path.open("a") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)

        temp_path = None

        try:
            if not file_path.exists():
                raise LookupError("Queue is empty")

            content = file_path.read_text(encoding="utf-8")
            names = content.splitlines()

            if not names or not names[0]:
                raise LookupError("Queue is empty")

            first_name = names[0]
            remaining_names = names[1:]

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=file_path.parent,
                prefix=".queue_",
                suffix=".tmp",
                delete=False
            ) as temp_file:
                temp_path = Path(temp_file.name)
                temp_file.write(
                    "".join(name + "\n" for name in remaining_names)
                )

            os.replace(temp_path, file_path)
            temp_path = None

            return first_name

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

            fcntl.flock(lock_file, fcntl.LOCK_UN)
