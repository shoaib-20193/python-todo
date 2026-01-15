import tkinter as tk
from tkinter import ttk, messagebox
import time, json, os, datetime

FILE = "todos.txt"

PRIORITY_MAP = {1: "HIGH", 2: "MED", 3: "LOW"}
PRIORITY_REV = {"HIGH": 1, "MED": 2, "LOW": 3}

CLEANUP_OPTIONS = {
    "Older than 1 day": 86400,
    "Older than 2 days": 2 * 86400,
    "Older than 3 days": 3 * 86400,
    "Older than 1 week": 7 * 86400,
    "Older than 1 month": 30 * 86400,
    "Delete ALL": None
}

# ---------- Data ----------
def load_todos():
    if not os.path.exists(FILE):
        return []
    with open(FILE, "r") as f:
        return [json.loads(l) for l in f]

def save_todos(todos):
    with open(FILE, "w") as f:
        for t in todos:
            f.write(json.dumps(t) + "\n")

# ---------- Helpers ----------
def parse_date(date_str):
    return datetime.datetime.strptime(date_str, "%Y-%m-%d")

def build_times():
    return [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]

def is_focus_on_combobox():
    widget = root.focus_get()
    return isinstance(widget, ttk.Combobox)

def handle_enter(event):
    widget = root.focus_get()

    # If focus is on a Combobox, open it instead of submitting
    if isinstance(widget, ttk.Combobox):
        widget.event_generate("<Down>")
        return "break"

    # If focus is on Entry (task text), add task
    if widget == entry:
        add_todo()
        return "break"


# ---------- UI Logic ----------
list_index_map = []

def refresh():
    listbox.delete(0, tk.END)
    list_index_map.clear()

    grouped = {}
    for t in todos:
        day = datetime.date.fromtimestamp(t["due_ts"])
        grouped.setdefault(day, []).append(t)

    for day in sorted(grouped):
        header = f"=== {day} ({day.strftime('%A')}) ==="
        listbox.insert(tk.END, header)
        listbox.itemconfig(tk.END, foreground="gray")
        list_index_map.append(None)  # header placeholder

        day_tasks = sorted(
            grouped[day],
            key=lambda x: (x["due_ts"], x["priority"])
        )

        for t in day_tasks:
            due = datetime.datetime.fromtimestamp(t["due_ts"])
            line = f"[{PRIORITY_MAP[t['priority']]:4}] {due:%H:%M}  {t['text']:<30} ({t['duration']})"
            listbox.insert(tk.END, line)
            list_index_map.append(t)

def add_todo(event=None):
    text = entry.get().strip()
    if not text:
        return

    try:
        day = int(day_var.get())
        month = int(month_var.get())
        year = int(year_var.get())

        hour, minute = map(int, time_var.get().split(":"))
        due = datetime.datetime(year, month, day, hour, minute)
        now = datetime.datetime.now()
        if due < now:
            messagebox.showerror("Invalid time", "You cannot create a task in the past.")
            return


    except Exception:
        messagebox.showerror("Invalid date", "Invalid date selection.")
        return


    todos.append({
        "id": int(time.time() * 1000),
        "text": text,
        "priority": PRIORITY_REV[priority_var.get()],
        "duration": duration_var.get(),
        "created": time.time(),
        "due_ts": due.timestamp()
    })

    save_todos(todos)
    entry.delete(0, tk.END)
    refresh()
    entry.focus_set()

def bump_priority(delta):
    sel = listbox.curselection()
    if not sel:
        return

    idx = sel[0]
    task = list_index_map[idx]
    if task is None:
        return

    task["priority"] = max(1, min(3, task["priority"] + delta))
    save_todos(todos)
    refresh()

def bulk_cleanup(event=None):
    option = cleanup_var.get()
    if option not in CLEANUP_OPTIONS:
        return

    if option == "Delete ALL":
        targets = todos[:]
    else:
        cutoff = time.time() - CLEANUP_OPTIONS[option]
        targets = [t for t in todos if t["created"] < cutoff]

    if not targets:
        messagebox.showinfo("Nothing to delete", "No matching tasks.")
        return

    if not messagebox.askyesno(
        "Confirm deletion",
        f"This will permanently delete {len(targets)} tasks.\nProceed?"
    ):
        return

    for t in targets:
        todos.remove(t)

    save_todos(todos)
    refresh()

def focus_list(event=None):
    listbox.focus_set()
    if listbox.size():
        listbox.selection_set(0)

def focus_entry(event=None):
    entry.focus_set()

def clear_entry(event=None):
    entry.delete(0, tk.END)

# ---------- Help ----------
def show_help(event=None):
    help_win = tk.Toplevel(root)
    help_win.title("Help / Key Bindings")
    help_win.geometry("420x420")
    help_win.resizable(False, False)
    help_win.transient(root)
    help_win.grab_set()

    text = tk.Text(help_win, wrap="word")
    text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    help_text = """
DAILY TODO — USAGE GUIDE

GENERAL
F1              Open help
Tab             Navigate UI
Esc             Clear text entry

TASK CREATION
Type text       Task description
Enter           Add task
Ctrl+N          Focus entry

TASK LIST
Ctrl+L          Focus list
Up / Down       Navigate tasks

PRIORITY
Ctrl+Up         Increase priority
Ctrl+Down       Decrease priority

CLEANUP
Select option → Press Enter
All deletions require confirmation

DESIGN
• Keyboard-first
• No auto deletion
• Safe bulk cleanup
• Date + time aware
"""

    text.insert("1.0", help_text.strip())
    text.config(state="disabled")
    help_win.bind("<Escape>", lambda e: help_win.destroy())
    help_win.focus_set()

# ---------- App ----------
todos = load_todos()

root = tk.Tk()
root.title("Daily Todo")
root.geometry("540x580")
root.resizable(False, False)

# Top bar
top = tk.Frame(root)
top.pack(fill=tk.X, padx=5, pady=5)

tk.Button(top, text="Help (F1)", command=show_help)\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

cleanup_var = tk.StringVar(value="Cleanup")
cleanup = ttk.Combobox(
    top,
    textvariable=cleanup_var,
    values=list(CLEANUP_OPTIONS.keys()),
    state="readonly"
)
cleanup.pack(side=tk.LEFT, expand=True, fill=tk.X)

def open_cleanup_dropdown(e):
    cleanup.event_generate("<Down>")
    return "break"

cleanup.bind("<Return>", open_cleanup_dropdown)
cleanup.bind("<<ComboboxSelected>>", lambda e: bulk_cleanup())


# List
listbox = tk.Listbox(root, height=15)
listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

# Entry
entry = tk.Entry(root)
entry.pack(fill=tk.X, padx=5)
entry.focus_set()

# Options
opts = tk.Frame(root)
opts.pack(fill=tk.X, padx=5, pady=4)

priority_var = tk.StringVar(value="MED")
priority_cb = ttk.Combobox(
    opts,
    textvariable=priority_var,
    values=["HIGH", "MED", "LOW"],
    state="readonly"
)
priority_cb.pack(side=tk.LEFT, expand=True, fill=tk.X)
priority_cb.bind("<Return>", lambda e: priority_cb.event_generate("<Down>"))


duration_var = tk.StringVar(value="1h")
duration_cb = ttk.Combobox(
    opts,
    textvariable=duration_var,
    values=["0.5h", "1h", "1.5h", "2h"],
    state="readonly"
)
duration_cb.pack(side=tk.LEFT, expand=True, fill=tk.X)
duration_cb.bind("<Return>", lambda e: duration_cb.event_generate("<Down>"))


today = datetime.date.today()

day_var = tk.StringVar(value=f"{today.day:02d}")
month_var = tk.StringVar(value=f"{today.month:02d}")
year_var = tk.StringVar(value=str(today.year))

day_cb = ttk.Combobox(
    opts,
    textvariable=day_var,
    values=[f"{d:02d}" for d in range(1, 32)],
    state="readonly",
    width=4
)
day_cb.pack(side=tk.LEFT)
day_cb.bind("<Return>", lambda e: day_cb.event_generate("<Down>"))

month_cb = ttk.Combobox(
    opts,
    textvariable=month_var,
    values=[f"{m:02d}" for m in range(1, 13)],
    state="readonly",
    width=4
)
month_cb.pack(side=tk.LEFT)
month_cb.bind("<Return>", lambda e: month_cb.event_generate("<Down>"))

year_cb = ttk.Combobox(
    opts,
    textvariable=year_var,
    values=[str(today.year + i) for i in range(3)],
    state="readonly",
    width=6
)
year_cb.pack(side=tk.LEFT)
year_cb.bind("<Return>", lambda e: year_cb.event_generate("<Down>"))



time_var = tk.StringVar(value="09:00")
time_cb = ttk.Combobox(
    root,
    textvariable=time_var,
    values=build_times(),
    state="readonly"
)
time_cb.pack(fill=tk.X, padx=5)
time_cb.bind("<Return>", lambda e: time_cb.event_generate("<Down>"))


tk.Button(root, text="Add Task", command=add_todo)\
    .pack(fill=tk.X, padx=5, pady=5)

# Keyboard
root.bind("<Return>", handle_enter)
root.bind("<Control-Up>", lambda e: bump_priority(-1))
root.bind("<Control-Down>", lambda e: bump_priority(1))
root.bind("<Control-l>", focus_list)
root.bind("<Control-n>", focus_entry)
root.bind("<Escape>", clear_entry)
root.bind("<F1>", show_help)

refresh()
root.mainloop()
