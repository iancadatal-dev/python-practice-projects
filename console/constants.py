STATUS_STYLES = {
    "done": "bold green",
    "in-progress": "bold magenta",
    "todo": "bold white",
}

CANCELLED_DELETION_MSG = "[dim white]Deletion cancelled.[/]"

STATUS_MESSAGES = {
    "done": "[green]✅ Boom! Task crushed. You deserve a break![/]",
    "in-progress": "[magenta]🔄 Locked in! Keep that momentum going![/]",
    "todo": "[blue]📝 Back on the list. We'll get to it eventually![/]",
}

COMMANDS = (
    ("tracker -add | -a", r'"<description>" \[low | medium | high]', 'tracker -add "Buy groceries" high'),
    ("tracker -update | -u", '<id> "<new description>"', 'tracker -update 1 "Buy milk"'),
    ("tracker -list | -ls", r"\[todo | in-progress | done]", "tracker -ls todo"),
    ("tracker -show | -s", "<id>", "tracker -show 1"),
    ("tracker -find | -f", '"<keyword>"', 'tracker -find "milk"'),
    ("tracker -del | -d", "<id>", "tracker -del 1"),
    ("tracker -clear | -c", "<all | todo | in-progress | done>", "tracker -clear done"),
    ("tracker -status | -st", "<id> <todo | in-progress | done>", "tracker -status 1 done"),
    ("tracker -priority | -p", "<id> <low | medium | high>", "tracker -priority 1 high"),
    ("tracker -due", "<id> <YYYY-MM-DD>", "tracker -due 1 2026-12-31"),
    ("tracker -sort", r"<id | due | cat | prio> \[-r]", "tracker -sort due -r"),
    ("tracker -stats", "-", "tracker -stats"),
    ("tracker -help | -h", "-", "tracker -help"),
)

PRIORITY_STYLES = {
    "high": "bold red",
    "medium": "bold blue",
    "low": "bold green",
}

PRIORITY_MESSAGES = {
    "high": "[red]🔥 Red alert! Drop everything and tackle this first![/]",
    "medium": "[yellow]⚡ Medium priority. Important, but don't panic yet.[/]",
    "low": "[green]🌿 Low priority. Future you can handle this one![/]",
}

STATS_KEYS = (
    "Todo",
    "In-progress",
    "Done",
    "Total tasks",
    "Completion rate",
)

SORT_TITLES = {
    "id": "ID",
    "due": "Date",
    "cat": "Status",
    "prio": "Priority",
}

DAYS_LEFT_STYLES = {
    "completed": "bold dim green",
    "overdue": "bold red",      
    "urgent": "bold orange1",      
    "soon": "bold yellow",      
    "normal": "bold green",     
    "none": "dim white",        
}