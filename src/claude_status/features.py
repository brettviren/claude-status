"""Detect optional local features (ssh keys, gpg keyring, gpu) for the status line."""
from __future__ import annotations
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Features:
    ssh: bool = False
    gpg: bool = False
    gpu: bool = False


def _dir_has_entries(path: Path) -> bool:
    try:
        return any(path.iterdir())
    except OSError:
        return False


def check() -> Features:
    home = Path.home()
    return Features(
        ssh=_dir_has_entries(home / '.ssh'),
        gpg=_dir_has_entries(home / '.gnupg'),
        gpu=os.path.exists('/dev/nvidia-uvm'),
    )
