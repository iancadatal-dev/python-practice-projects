from datetime import datetime
from typing import Any
from tasks.storage import load_tasks, save_updated_tasks

def _is_valid_task(task: str) -> None:
    if not isinstance(task, str):
        raise TypeError(f"Error: Task must be a string.")
    
    if not task.strip():
        raise ValueError(f"Error: Task description cannot be empty.")

def _generate_id(_existing_ids: list[str]) -> str:
    _next_id = str(max([int(task_id) for task_id in _existing_ids], default = 0) + 1)
    return _next_id

def _generate_timestamp() -> str:
    _now = datetime.now()
    return _now.strftime('%Y-%m-%d %I:%M:%S %p')

def _is_valid_id(task_id: str, existing_ids: list[str]) -> None:
    if task_id not in existing_ids:
        raise ValueError(f"Error: Task with ID {task_id} does not exist.")

def _is_valid_status(status: str) -> None:
    if not isinstance(status, str):
        raise TypeError(f"Error: Status must be a string.")

    if status.casefold() not in ("todo", "in-progress", "done"):
        raise ValueError(f"Error: Invalid status '{status}'. Must be 'todo', 'in-progress', or 'done'.")   

class Tracker:
    """Manages task creation, updates, status changes, filtering, and deletion."""
    def __init__(self) -> None:
        self.tasks: dict[str, dict[str, Any]] = load_tasks()
        self._existing_ids = list(self.tasks)

    def add_task(self, task: str) -> None:
        _is_valid_task(task)
        _task_id = _generate_id(self._existing_ids)
        _timestamp = _generate_timestamp()
        self._existing_ids.append(_task_id)

        self.tasks[_task_id] = {
            "task_description": task.capitalize(),
            "status": "todo",
            "created_at": _timestamp,
        }
        save_updated_tasks(self.tasks)

    def update_task(self, task_id: str, updated_task: str) -> None:
        _is_valid_id(task_id, self._existing_ids)
        _is_valid_task(updated_task)
        _updated_timestamp = _generate_timestamp()

        self.tasks[task_id]["task_description"] = updated_task.capitalize()
        self.tasks[task_id]["updated_at"] = _updated_timestamp

        save_updated_tasks(self.tasks)
        
    def mark_task(self, task_id: str, status: str) -> None:
        _is_valid_id(task_id, self._existing_ids)
        _is_valid_status(status)

        status = status.casefold()
        _updated_timestamp = _generate_timestamp()

        self.tasks[task_id]["status"] = status
        self.tasks[task_id]["updated_at"] = _updated_timestamp
        save_updated_tasks(self.tasks)

    def list_task(self, status: str | None = None) -> dict[str, dict[str, Any]]:
        if status is not None:
            _is_valid_status(status)
            status = status.casefold()

            return {
                task_id: task_info
                for task_id, task_info in self.tasks.items()
                if task_info.get("status", "").casefold() == status
            }
        
        return self.tasks

    def delete_task(self, task_id: str) -> None:
        _is_valid_id(task_id, self._existing_ids)

        self._existing_ids.remove(task_id)
        del self.tasks[task_id]

        save_updated_tasks(self.tasks)