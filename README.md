# Task Tracker CLI

A modular command-line task tracker built in Python using the `rich` library for clean tables, panels, and color-coded status messages. Tasks are saved locally in JSON format.

## Features

- Add, update, list, view details, search, and delete tasks
- Track task status (`todo`, `in-progress`, `done`) and priority (`low`, `medium`, `high`)
- Set due dates (`YYYY-MM-DD`) with automatic **Days left** calculation (`Overdue`, `Completed`, or countdown)
- Sort tasks by ID, due date (tasks without due dates always stay at the bottom), status, or priority in ascending or descending order
- View task statistics (counts and completion rate)
- Bulk clear all tasks or clear by status with confirmation prompts
- Local JSON persistence in `database/tasks.json`
- Unit test suite covering constants, storage, tracker logic, and CLI output

## Project Structure

```text
task_tracker/
├── console/
│   ├── console.py       # CLI routing and Rich display functions
│   └── constants.py     # Styles, messages, and help command table
├── tasks/
│   ├── tracker.py       # Core task logic and validation helpers
│   └── storage.py       # JSON load and save handlers
├── database/
│   └── tasks.json       # Auto-created local task storage
├── tests/
│   └── tests.py         # Unit tests
└── README.md
```

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/iancadatal-dev/python-practice-projects.git
   cd python-practice-projects/task-tracker-cli
   ```

2. Install dependencies:
   ```bash
   pip install rich
   ```

3. Install the CLI in editable mode (if using `pyproject.toml`):
   ```bash
   pip install -e .
   ```

## Commands

| Command | Arguments | Example |
| :--- | :--- | :--- |
| `tracker -add` \| `-a` | `"<description>" [low \| medium \| high]` | `tracker -add "Buy groceries" high` |
| `tracker -update` \| `-u` | `<id> "<new description>"` | `tracker -update 1 "Buy milk"` |
| `tracker -list` \| `-ls` | `[todo \| in-progress \| done]` | `tracker -ls todo` |
| `tracker -show` \| `-s` | `<id>` | `tracker -show 1` |
| `tracker -find` \| `-f` | `"<keyword>"` | `tracker -find "milk"` |
| `tracker -del` \| `-d` | `<id>` | `tracker -del 1` |
| `tracker -clear` \| `-c` | `<all \| todo \| in-progress \| done>` | `tracker -clear done` |
| `tracker -status` \| `-st` | `<id> <todo \| in-progress \| done>` | `tracker -status 1 done` |
| `tracker -priority` \| `-p` | `<id> <low \| medium \| high>` | `tracker -priority 1 high` |
| `tracker -due` | `<id> <YYYY-MM-DD>` | `tracker -due 1 2026-12-31` |
| `tracker -sort` | `<id \| due \| cat \| prio> [-r]` | `tracker -sort due -r` |
| `tracker -stats` | — | `tracker -stats` |
| `tracker -help` \| `-h` | — | `tracker -help` |

## Running Unit Tests

Run all unit tests from the project root:

```bash
python -m unittest discover -s tests -v
```