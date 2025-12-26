# src/utils.py
from pathlib import Path

def ensure_dirs(*paths: Path) -> None:
    """Crea directorios si no existen."""
    for p in paths:
        p.mkdir(parents=True, exist_ok=True)
