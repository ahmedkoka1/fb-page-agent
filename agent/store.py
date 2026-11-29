import json
from .config import STATE


def load(name, default):
    p = STATE / name
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default


def save(name, data):
    (STATE / name).write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
