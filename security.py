import os
from urllib.parse import unquote


def normalize_rel_path(p: str) -> str:
    p = unquote(p)
    p = p.lstrip("/")
    p = os.path.normpath(p)
    if p in (".", ""):
        return ""
    return p


def safe_join(base_dir: str, user_rel: str) -> str:
    """
    Evita Path Traversal:
    - Normaliza la ruta
    - Resuelve a ruta absoluta
    - Comprueba que sigue dentro de base_dir
    """
    rel = normalize_rel_path(user_rel)

    base_abs = os.path.abspath(base_dir)
    full_abs = os.path.abspath(os.path.join(base_abs, rel))

    if full_abs != base_abs and not full_abs.startswith(base_abs + os.sep):
        raise ValueError("Path traversal detected")

    return full_abs
