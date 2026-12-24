from json import load, dump, JSONDecodeError
from pathlib import Path
from typing import Any

_DATABASE_DIR = Path(__file__).resolve().parent.parent / "database"
_TASKS_FILE = _DATABASE_DIR / "tasks.json"

def _ensure_db_dir() -> None:
    _DATABASE_DIR.mkdir(parents = True, exist_ok = True)
    
def load_tasks() -> dict[str, dict[str, Any]]:
    try:
        _ensure_db_dir()
        with open(_TASKS_FILE, "r", encoding="UTF-8") as tasks_file:
            loaded_tasks_file = load(tasks_file)
    except (FileNotFoundError, JSONDecodeError):
        return {}

    if not isinstance(loaded_tasks_file, dict):
        raise TypeError("Corrupted tasks file: expected a JSON object.")
    return loaded_tasks_file
    

def save_updated_tasks(current_tasks: dict[str, dict[str, Any]]) -> None:
    _ensure_db_dir()
    with open(_TASKS_FILE, "w", encoding="UTF-8") as loaded_tasks_file:
        dump(current_tasks, loaded_tasks_file, indent = 4)