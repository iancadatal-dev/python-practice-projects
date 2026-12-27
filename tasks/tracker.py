from datetime import datetime, date
from tasks.storage import load_tasks, save_updated_tasks

CATEGORY_ORDERS = {
    "todo": 1,
    "in-progress": 2,
    "done": 3
}

PRIORITY_ORDERS = {
    "low": 1,
    "medium": 2,
    "high": 3
}

def get_days_left(valid_due_date: str) -> str:
    today = date.today()

    if not valid_due_date or valid_due_date == "-":
        return "-"
    
    parsed_due_date = datetime.strptime(valid_due_date, "%Y-%m-%d").date()
    if parsed_due_date >= today:
        days_left = (parsed_due_date - today).days
        return str(max(days_left, 0))
    
    return "Overdue"


def _is_valid_due_date(raw_due_date: str) -> str:
    cleaned_due_date = raw_due_date.strip()
    try:
        parsed_due_date = datetime.strptime(cleaned_due_date, "%Y-%m-%d")
        return parsed_due_date.strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError(f"Error: Invalid due date '{cleaned_due_date}'. Use YYYY-MM-DD (e.g., 2026-12-31).")

def is_valid_sort_order(sort_order: str) -> str:
    normalized_sort_order = sort_order.strip().casefold()

    if normalized_sort_order not in ("id", "cat", "prio", "due"):
        raise ValueError(f"Invalid sort_order '{sort_order}'. Must be one of: 'id', 'due', 'cat', 'prio'.")
    return normalized_sort_order

def _is_valid_task(task: str) -> str:
    if not task.strip():
        raise ValueError("Error: Task description cannot be empty.")
    return task.capitalize()

def _generate_id(existing_ids: list[str]) -> str:
    next_id = str(max([int(task_id) for task_id in existing_ids], default = 0) + 1)
    return next_id

def _generate_timestamp() -> str:
    now = datetime.now()
    return now.strftime('%Y-%m-%d %H:%M:%S')

def is_valid_id(task_id: str, existing_ids: list[str]) -> str:
    cleaned_id = task_id.strip()
    if not cleaned_id:
        raise ValueError("Error: Task ID cannot be empty.")
    if cleaned_id not in existing_ids:
        raise ValueError(f"Error: Task with ID {cleaned_id} does not exist.")
    return cleaned_id

def is_valid_status(status: str) -> str: 
    normalized_status = status.strip().casefold()
    if normalized_status not in ("todo", "in-progress", "done"):
        raise ValueError(f"Error: Invalid status '{normalized_status}'. Must be 'todo', 'in-progress', or 'done'.")
    return normalized_status

def _is_valid_priority(raw_priority: str | None) -> str:
    if raw_priority is None:
        return "low"
    normalized_priority = raw_priority.strip().casefold()
    if normalized_priority not in ("low", "medium", "high"):
        raise ValueError(f"Error: Invalid priority '{normalized_priority}'. Must be 'low', 'medium', or 'high'.")
    return normalized_priority

class Tracker:
    """Manages task creation, updates, status, priority, due dates, filtering, searching, sorting, statistics, and deletion."""

    def __init__(self) -> None:
        self.tasks: dict[str, dict[str, str]] = load_tasks()
        self.existing_ids = list(self.tasks)

    def add_task(self, task: str, priority: str | None = None) -> None:
        valid_priority = _is_valid_priority(priority)
        valid_task = _is_valid_task(task)
        task_id = _generate_id(self.existing_ids)
        timestamp = _generate_timestamp()
        self.existing_ids.append(task_id)

        self.tasks[task_id] = {
            "task_description": valid_task,
            "status": "todo",
            "priority": valid_priority,
            "created_at": timestamp,
        }
        save_updated_tasks(self.tasks)

    def update_task(self, task_id: str, updated_task: str) -> str:
        valid_task_id = is_valid_id(task_id, self.existing_ids)
        valid_updated_task = _is_valid_task(updated_task)
        self.tasks[valid_task_id]["task_description"] = valid_updated_task
        self.tasks[valid_task_id]["updated_at"] = _generate_timestamp()
        save_updated_tasks(self.tasks)
        return valid_task_id
        
    def mark_task_status(self, task_id: str, status: str) -> str: 
        valid_task_id = is_valid_id(task_id, self.existing_ids)
        valid_status = is_valid_status(status)
        self.tasks[valid_task_id]["status"] = valid_status
        self.tasks[valid_task_id]["updated_at"] = _generate_timestamp()
        save_updated_tasks(self.tasks)
        return valid_status

    def list_tasks(self, status: str | None = None) -> dict[str, dict[str, str]]:
        if status is not None:
            valid_status = is_valid_status(status)

            return {
                task_id: task_info
                for task_id, task_info in self.tasks.items()
                if task_info["status"].casefold() == valid_status
            }
        return self.tasks

    def delete_task(self, task_id: str) -> str:
        valid_task_id = is_valid_id(task_id, self.existing_ids)
        self.existing_ids.remove(valid_task_id)
        del self.tasks[valid_task_id]
        save_updated_tasks(self.tasks)
        return valid_task_id

    def search_tasks(self, keyword: str) -> dict[str, dict[str, str]]:
        if not keyword.strip():
            raise ValueError("Error: Search keyword cannot be empty or whitespace.")

        valid_keyword = keyword.strip().casefold()

        return {
            task_id: task_info
            for task_id, task_info in self.tasks.items()
            if valid_keyword in task_info["task_description"].strip().casefold()
        }

    def get_task_details(self, task_id: str) -> tuple[str, dict[str, str]]:
        valid_task_id = is_valid_id(task_id, self.existing_ids)
        task_info = self.tasks[valid_task_id]
        return (valid_task_id, task_info)

    def mark_task_priority(self, task_id: str, raw_priority: str) -> str:
        valid_task_id = is_valid_id(task_id, self.existing_ids)
        valid_priority = _is_valid_priority(raw_priority)
        self.tasks[valid_task_id]["priority"] = valid_priority
        self.tasks[valid_task_id]["updated_at"] = _generate_timestamp()
        save_updated_tasks(self.tasks)
        return valid_priority

    def clear_all(self, status: str | None = None) -> int:
        if not self.tasks:
            raise ValueError("Error: No tasks available to clear.")
        before_count = len(self.tasks)
        if status is not None:
            valid_status = is_valid_status(status)
            self.tasks = {
                task_id: task_info
                for task_id, task_info in self.tasks.items()
                if valid_status != task_info["status"]
            }
            removed_count = before_count - len(self.tasks)
            self.existing_ids = [task_id for task_id, _ in self.tasks.items()]
            save_updated_tasks(self.tasks)
            return removed_count
        self.tasks.clear()
        self.existing_ids.clear()
        save_updated_tasks(self.tasks)
        return before_count

    def get_tasks_stats(self) -> dict[str, int |  float]:
        if not self.tasks:
            raise ValueError("Error: No tasks found to calculate statistics.")
        total_tasks = len(self.tasks)

        pending = 0
        in_progress = 0
        done = 0

        for _, task_info in self.tasks.items():
            match task_info["status"]:
                case "todo":
                    pending += 1
                case "in-progress":
                    in_progress += 1
                case "done":
                    done += 1
        completion_rate = (done / total_tasks * 100) if total_tasks else 0.0

        return {
            "todo": pending,
            "in_progress": in_progress,
            "done": done,
            "total_tasks": total_tasks,
            "completion_rate": completion_rate,
        }

    def sort_tasks(self, raw_sort_order: str, is_reverse: bool = False) -> dict[str, dict[str, str]]:
        valid_sort_order = is_valid_sort_order(raw_sort_order)
        fallback = date.min if is_reverse else date.max
        match valid_sort_order:
            case "id":
                key_func = lambda task: int(task[0])
            case "due":
                key_func = lambda task: (
                    datetime.strptime(task[1]["due_date"], "%Y-%m-%d").date()
                    if task[1].get("due_date")
                    else fallback
                )
            case "cat":
                key_func = lambda task: CATEGORY_ORDERS[task[1]["status"]]
            case "prio":
                key_func = lambda task: PRIORITY_ORDERS[task[1]["priority"]]
                
        return dict(sorted(self.tasks.items(), key = key_func, reverse = is_reverse))

    def set_due_date(self, task_id: str, raw_due_date: str) -> str:
        valid_task_id = is_valid_id(task_id, self.existing_ids)
        valid_due_date = _is_valid_due_date(raw_due_date)
        self.tasks[valid_task_id]["due_date"] = valid_due_date
        self.tasks[valid_task_id]["updated_at"] = _generate_timestamp()
        save_updated_tasks(self.tasks)
        return valid_due_date