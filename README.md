# Task Tracker CLI

A lightweight, modular command-line task tracker built with Python's standard library and [`rich`](https://github.com/Textualize/rich) for styled terminal tables and colored feedback. Tasks are persisted locally in a JSON file so your list stays saved between sessions.

## Features

- **Add, Update, & Delete Tasks** — Full CRUD operations with automatic ID generation and timestamps (`created_at` and `updated_at`).
- **Status Tracking** — Mark tasks as `todo`, `in-progress`, or `done` (case-insensitive) with custom colored confirmation messages.
- **Filterable Listing** — View all tasks or filter by status inside formatted `rich` tables.
- **Input Validation** — Rejects empty descriptions, invalid statuses, and non-existent task IDs with clear error messages.
- **Safe JSON Persistence** — Automatically creates the `database/` folder and `tasks.json` file, handling missing or corrupted files gracefully.
- **Clean Architecture** — Strict separation of concerns across `storage`, `tracker`, and `console` modules.

## Project Structure

```text
task_tracker/
├── console/
│   ├── __init__.py
│   └── console.py       # CLI routing (match/case), Rich tables & user messages
├── tasks/
│   ├── __init__.py
│   ├── storage.py       # Path-safe JSON file loading and saving
│   └── tracker.py       # Pure business logic, validation & task management
├── database/
│   └── tasks.json       # Auto-created local JSON storage
├── pyproject.toml       # Package metadata & CLI entry point
└── README.md
```

## Installation

1. **Clone the repository and navigate into the project folder:**
   ```bash
   git clone <your-repo-url>
   cd task_tracker
   ```

2. **Create and activate a virtual environment (recommended):**
   ```bash
   python -m venv venv
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies and register the CLI command:**
   ```bash
   pip install rich
   pip install -e .
   ```

## Usage

Once installed, run `tracker` from any directory:

| Command | Arguments | Example | Description |
| :--- | :--- | :--- | :--- |
| `tracker add` | `"<description>"` | `tracker add "Buy groceries"` | Adds a new task with status `todo`. |
| `tracker update` | `<id> "<new description>"` | `tracker update 1 "Buy milk and bread"` | Updates an existing task's description. |
| `tracker mark` | `<id> <todo \| in-progress \| done>` | `tracker mark 1 in-progress` | Changes a task's status and updates its timestamp. |
| `tracker list` | `[todo \| in-progress \| done]` | `tracker list done` | Displays all tasks, or filters by status. |
| `tracker delete` | `<id>` | `tracker delete 1` | Deletes a task by its ID. |
| `tracker help` | — | `tracker help` | Displays the formatted commands table. |

## Tech Stack

- **Python 3.10+** (uses `match / case` pattern matching and modern type hints)
- **Standard Library:** `json`, `pathlib`, `datetime`, `sys`, `typing`
- **Terminal UI:** [`rich`](https://github.com/Textualize/rich)