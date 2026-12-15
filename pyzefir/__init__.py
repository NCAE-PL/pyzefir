import os
from pathlib import Path


def _read_version() -> str:
    root = Path(__file__).resolve().parents[1]
    text = root.joinpath("__version__.py").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("__version__"):
            return line.split("=", 1)[1].strip().strip("\"'")
    return "0.0.0"


__version__ = _read_version()

ROOT_DIR = Path(os.path.abspath(__file__))
