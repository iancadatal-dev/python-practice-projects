from sys import argv, exit
from tasks.tracker import Tracker, is_valid_status, is_valid_id, is_valid_sort_order, get_days_left
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Confirm
from console import constants as cons

console = Console(highlight = False, highlighter = None) 

def show_help() -> None:
    table = Table(
        title = "[bold blue]COMMANDS[/]",
        show_lines = True,
        header_style = "bold magenta",
        expand = True       
    )

    table.add_column("Command", style = "cyan", justify = "left")
    table.add_column("Argument", justify = "left")
    table.add_column("Sample", justify = "left")

    for cmd, args, sample in cons.COMMANDS:
        table.add_row(cmd, args, sample)
    console.print(table)

def get_days_left_style(days_left: str) -> str:
    if days_left == "-":
        days_left_style = cons.DAYS_LEFT_STYLES["none"]
    elif days_left == "Overdue":
        days_left_style = cons.DAYS_LEFT_STYLES["overdue"]
    elif days_left == "Completed":
        days_left_style = cons.DAYS_LEFT_STYLES["completed"]
    else:
        days_num = int(days_left)
        if days_num <= 1:
            days_left_style = cons.DAYS_LEFT_STYLES["urgent"]
        elif days_num <= 3:
            days_left_style = cons.DAYS_LEFT_STYLES["soon"]
        else:
            days_left_style = cons.DAYS_LEFT_STYLES["normal"]

    return days_left_style

def display_tasks(tasks: dict[str, dict[str, str]], title: str = "all tasks", empty_message: str = "No tasks found.") -> None:
    if not tasks:
        console.print(f"[yellow]{empty_message}[/]")
        return
                 
    table = Table(
        title = f"[bold blue]{title.upper()}[/]",
        show_lines = True,
        header_style = "bold yellow",
        expand = True
    )

    table.add_column("ID", style = "cyan", justify = "left")
    table.add_column("Task description", justify = "left")
    table.add_column("Status", justify = "left")
    table.add_column("Priority", justify = "left")
    table.add_column("Created at", justify = "left")
    table.add_column("Updated at", justify = "left")
    table.add_column("Due date", justify = "left")
    table.add_column("Days left", justify = "left")

    for task_id, task_info in tasks.items():
        status = task_info["status"]
        status_style = cons.STATUS_STYLES[status]
        styled_status = f"[{status_style}]{status.upper()}[/]"

        priority = task_info["priority"]
        priority_style = cons.PRIORITY_STYLES[priority]
        styled_priority = f"[{priority_style}]{priority.upper()}[/]"

        created_at = task_info["created_at"]
        updated_at = task_info.get("updated_at", "-")
        due_date = task_info.get("due_date", "-")
        days_left = "-" if due_date == "-" else "Completed" if status == "done" else get_days_left(due_date)

        days_left_style = get_days_left_style(days_left)
        styled_days_left = f"[{days_left_style}]{days_left}[/]"

        table.add_row(
            task_id,
            task_info["task_description"],
            styled_status, styled_priority,
            created_at,
            updated_at,
            due_date,
            styled_days_left
        )

    console.print(table)

def display_task_details(task: tuple[str, dict[str, str]]) -> None:
    task_id, task_info = task

    grid = Table.grid(padding = (0, 1))
    grid.add_column(width = 25, no_wrap = True) 
    grid.add_column(width = 2, no_wrap = True) 
    

    for info, detail in task_info.items():
        formatted_detail = detail
        if info == "task_description":
            formatted_detail = f"[green]{detail}[/]"
        if info == "status":
            formatted_detail = f"[{cons.STATUS_STYLES[detail]}]{detail.capitalize()}[/]"
        if info == "priority":
            formatted_detail = f"[{cons.PRIORITY_STYLES[detail]}]{detail.capitalize()}[/]"

        formatted_info = info.replace("_", " ").title()
        grid.add_row(formatted_info, ":", formatted_detail)

    due_date = task_info.get("due_date", "-")
    status  = task_info["status"]
    days_left = "-" if due_date == "-" else "Completed" if status == "done" else get_days_left(due_date)
    days_left_style = get_days_left_style(days_left)

    grid.add_row("Days Left", ":", f"[{days_left_style}]{days_left}[/]")

    panel = Panel(
        grid,
        title = f"[bold blue]TASK {task_id} DETAILS[/]",
        title_align = "left",
        padding = (1, 1)
    )
    console.print(panel)

def confirm_delete(prompt: str) -> bool:
    return Confirm.ask(f"[magenta]{prompt}[/]", console = console, default = False)

def display_tasks_stats(stats: dict[str, float | int]) -> None:
    lines = []
    for stats_key, (stat, value) in zip(cons.STATS_KEYS, stats.items()):
        if stat == "total_tasks":
            lines.append(f"\n[dark_red]{stats_key:<20}: {value}[/]")
            continue
        elif stat == "completion_rate":
            lines.append(f"[orange3]{stats_key:<20}: {value:.2f}%[/]")
            continue
        elif stat == "todo":
            lines.append(f"[blue]{stats_key:<20}: {value}[/]")
            continue
        elif stat == "in_progress":
            lines.append(f"[magenta]{stats_key:<20}: {value}[/]")
        elif stat == "done":
            lines.append(f"[green]{stats_key:<20}: {value}[/]")

    content = "\n".join(lines)

    panel = Panel(
        content, title = f"[bold green]TASKS STATISTICS[/]",
        expand = False,
        title_align = "left",
        padding = (1, 1)
    )
    console.print(panel)
   
def main() -> None:
    args = argv[1:]
    tracker = Tracker()

    try:
        match args:
            case [("-add" | "-a"), task_description]:
                tracker.add_task(task_description)
                console.print("[green]Task added successfully.[/]")
            case [("-add" | "-a"), task_description, raw_priority]:
                tracker.add_task(task_description, raw_priority)
                console.print("[green]Task added successfully.[/]")
            case [("-update" | "-u"), task_id, updated_task_description]:
                updated_id = tracker.update_task(task_id, updated_task_description)
                console.print(f"[yellow]Task {updated_id} updated successfully.[/]")
            case [("-status" | "-st"), task_id, status]:
                valid_status = tracker.mark_task_status(task_id, status)
                console.print(cons.STATUS_MESSAGES.get(valid_status))
            case [("-priority" | "-p"), task_id, raw_priority]:
                valid_priority = tracker.mark_task_priority(task_id, raw_priority)
                console.print(cons.PRIORITY_MESSAGES.get(valid_priority))
            case ["-due", task_id, raw_due_date]:
                valid_due_date = tracker.set_due_date(task_id, raw_due_date)
                console.print(f"[green]Due date set to {valid_due_date}.[/]")
            case [("-list" | "-ls")]:
                display_tasks(tracker.list_tasks())
            case [("-list" | "-ls"), status]:
                valid_status = is_valid_status(status)
                display_tasks(tracker.list_tasks(status), f"{valid_status} tasks", f"No '{valid_status}' tasks found.")
            case [("-show" | "-s"), task_id]:
                valid_task_details = tracker.get_task_details(task_id)
                display_task_details(valid_task_details)
            case [("-find" | "-f"), keyword]:
                matches = tracker.search_tasks(keyword)
                display_tasks(matches, f"Search results for '{keyword}'", f"No tasks found matching '{keyword}'.")
            case [("-del" | "-d"), task_id]:
                valid_task_id = is_valid_id(task_id, tracker.existing_ids)
                if confirm_delete(f"Are you sure you want to delete task {task_id}?"):
                    deleted_id = tracker.delete_task(valid_task_id)
                    console.print(f"[green]Task {deleted_id} deleted successfully.[/]")
                else:
                    console.print(cons.CANCELLED_DELETION_MSG)
            case [("-clear" | "-c"), "all"]:
                if confirm_delete("Are you sure you want to delete ALL tasks? This cannot be undone."):
                    cleared_count = tracker.clear_all()
                    console.print(f"[green]Successfully deleted {cleared_count} task(s).[/]")
                else:
                    console.print(cons.CANCELLED_DELETION_MSG)
            case [("-clear" | "-c"), raw_status]:
                valid_status = is_valid_status(raw_status)
                if confirm_delete(f"Are you sure you want to delete all '{valid_status}' tasks?"):
                    cleared_count = tracker.clear_all(valid_status)
                    console.print(f"[green]Successfully deleted {cleared_count} '{valid_status}' task(s).[/]")
                else:
                    console.print(cons.CANCELLED_DELETION_MSG)
            case ["-sort", raw_sort_order]:
                valid_sort_order = is_valid_sort_order(raw_sort_order)
                title = f"Tasks (Sorted by {cons.SORT_TITLES[valid_sort_order]} \u2013 Ascending)"
                display_tasks(tracker.sort_tasks(valid_sort_order), title)
            case ["-sort", raw_sort_order, "-r"]:
                valid_sort_order = is_valid_sort_order(raw_sort_order)
                title = f"Tasks (Sorted by {cons.SORT_TITLES[valid_sort_order]} \u2013 Descending)"
                display_tasks(tracker.sort_tasks(valid_sort_order, True), title)
            case ["-stats"]:
                display_tasks_stats(tracker.get_tasks_stats())
            case [("-help" | "-h")]:
                show_help()
            case _:
                console.print("[red]Error: invalid command or missing arguments. Type 'tracker -help' to get help.[/]")
                exit(1)
    except (TypeError, ValueError) as error:
        console.print(f"[red]{error}[/]")
        exit(1)
    exit(0)

if __name__ == "__main__":
    main()