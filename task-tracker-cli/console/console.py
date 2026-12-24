from sys import argv, exit
from tasks.tracker import Tracker
from typing import Any
from rich.console import Console
from rich.table import Table
from rich import print as rich_print
                        
console = Console() 

STATUS_STYLES = {
    "done": "bold green",
    "in-progress": "bold magenta",
    "todo": "bold white",
}

STATUS_MESSAGES = {
    "done": "[green]🎉 Task completed! Nice work.[/] ",
    "in-progress": "⭐ [magenta]Task is now in progress. Keep it up![/]",
    "todo": "📋 [blue]Task moved back to todo.[/]",
}

def show_help() -> None:
    table = Table(
        title = "[bold blue]COMMANDS[/]",
        show_lines = True,
        header_style = "bold magenta"        
    )

    commands = [
        ("tracker add", '"<description>"', 'tracker add "Buy groceries"'),
        ("tracker update", '<id> "<new description>"', 'tracker update 1 "Buy milk and bread"'),
        ("tracker mark", "<id> <todo | in-progress | done>", "tracker mark 1 in-progress"),
        ("tracker list", r"\[todo | in-progress | done]", "tracker list done"),
        ("tracker delete", "<id>", "tracker delete 1"),
    ]

    table.add_column("Command", style="cyan", justify="left")
    table.add_column("Argument", justify="left")
    table.add_column("Sample", justify="left")

    for cmd, args, sample in commands:
        table.add_row(cmd, args, sample)

    console.print(table)

def display_tasks(tasks: dict[str, dict[str, Any]], status: str | None = None) -> None:
    if not tasks:
        console.print("[yellow]No tasks found.[/]")
        return
    
    title = "ALL TASKS" if status is None else f"{status.upper()} TASKS"                 
    table = Table(
        title = f"[bold blue]{title}[/]",
        show_lines = True,
        header_style = "bold yellow"
    )

    table.add_column("ID", style="cyan", justify="left")
    table.add_column("Task description", justify="left")
    table.add_column("Status", justify="left")

    for task_id, task_info in tasks.items():
        raw_status = task_info["status"].casefold()
        style = STATUS_STYLES.get(raw_status, "bold white")
        styled_status = f"[{style}]{raw_status.upper()}[/]"
        table.add_row(task_id, task_info["task_description"], styled_status)

    console.print(table)
        
def main() -> None:
    args = argv[1:]
    tracker = Tracker()

    try:
        match args:
            case ["add", task_description]:
                tracker.add_task(task_description)
                rich_print(f"[green]Task added successfully.[/]")
            case ["update", task_id, updated_task_description]:
                tracker.update_task(task_id, updated_task_description)
                rich_print(f"[yellow]Task updated successfully.[/]")
                
            case ["mark", task_id, status]:
                tracker.mark_task(task_id, status)
                rich_print(f"{STATUS_MESSAGES.get(status.casefold())}")
            case ["list"]:
                display_tasks(tracker.list_task())
            case ["list", ("todo" | "in-progress" | "done") as status]:
                display_tasks(tracker.list_task(status), status)
            case ["delete", task_id]:
                tracker.delete_task(task_id)
                rich_print(f"[red]Task deleted successfully.[/]")
            case ["help"]:
                show_help()
            case _:
                rich_print(f"[red]Error: invalid command or missing arguments. Type 'tracker help' to get help.[/]")
                exit(1)
    except (TypeError, ValueError) as error:
        rich_print(f"[red]{error}[/]")
        exit(1)
    exit(0)

if __name__ == "__main__":
    main()