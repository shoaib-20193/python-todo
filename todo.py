import tkinter as tk
from tkinter import messagebox
import time, json, os

FILE = "todos.txt"

PRIORITY_MAP = {1: "HIGH", 2: "MED", 3: "LOW"}
PRIORITY_REV = {"HIGH": 1, "MED": 2, "LOW": 3}

SECONDS = {
    "1 day": 86400,
    "2 days": 2 * 86400,
    "3 days": 3 * 86400,
    "1 week": 7 * 86400,
    "1 month": 30 * 86400
}

# ---------- Data ----------
def load_todos():
    todos = []
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            for line in f:
                todos.append(json.loads(line))
    return todos

def save_todos(todos):
    with open(FILE, "w") as f:
        for t in todos:
            f.write(json.dumps(t) + "\n")

# ---------- UI Logic ----------
def refresh():
    listbox.delete(0, tk.END)
    todos.sort(key=lambda t: t["priority"])
    for t in todos:
        age_days = int((time.time() - t["created"]) / 86400)
        display = (
            f'[{PRIORITY_MAP[t["priority"]]}] '
            f'{t["text"]} '
            f'({t["duration"]}) '
            f'@ {t["planned"]} '
            f'[{age_days}d]'
        )
        listbox.insert(tk.END, display)

def add_todo(event=None):
    text = entry.get().strip()
    if not text:
        return

    todos.append({
        "id": int(time.time() * 1000),
        "text": text,
        "planned": time_var.get(),
        "priority": PRIORITY_REV[priority_var.get()],
        "duration": duration_var.get(),
        "created": time.time()
    })

    save_todos(todos)
    entry.delete(0, tk.END)
    refresh()
    entry.focus_set()

def bump_priority(delta):
    sel = listbox.curselection()
    if not sel:
        return
    t = todos[sel[0]]
    t["priority"] = max(1, min(3, t["priority"] + delta))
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

# ---------- Bulk Cleanup ----------
def bulk_delete(option):
    if option == "Delete ALL":
        targets = todos[:]
    else:
        threshold = SECONDS[option]
        now = time.time()
        targets = [t for t in todos if now - t["created"] > threshold]

    if not targets:
        messagebox.showinfo("Nothing to delete", "No tasks match this condition.")
        return

    confirm = messagebox.askyesno(
        "Confirm deletion",
        f"This will permanently delete {len(targets)} tasks.\n\nProceed?"
    )

    if not confirm:
        return

    for t in targets:
        todos.remove(t)

    save_todos(todos)
    refresh()

# ---------- Help ----------
def show_help(event=None):
    help_win = tk.Toplevel(root)
    help_win.title("Help / Key Bindings")
    help_win.geometry("400x380")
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
Use Cleanup menu to delete tasks by age
All deletions require confirmation

DESIGN NOTES
• No automatic deletion
• You control data lifespan
• Bulk actions only (safer)
"""

    text.insert("1.0", help_text.strip())
    text.config(state="disabled")
    help_win.bind("<Escape>", lambda e: help_win.destroy())
    help_win.focus_set()

# ---------- App ----------
todos = load_todos()

root = tk.Tk()
root.title("Daily Todo")
root.geometry("440x520")
root.resizable(False, False)

# Top bar
top_bar = tk.Frame(root)
top_bar.pack(fill=tk.X, padx=5, pady=5)

tk.Button(top_bar, text="Help (F1)", command=show_help)\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

cleanup_var = tk.StringVar(value="Cleanup")
cleanup_menu = tk.OptionMenu(
    top_bar,
    cleanup_var,
    "1 day",
    "2 days",
    "3 days",
    "1 week",
    "1 month",
    "Delete ALL",
    command=bulk_delete
)
cleanup_menu.pack(side=tk.LEFT, expand=True, fill=tk.X)

listbox = tk.Listbox(root)
listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

entry = tk.Entry(root)
entry.pack(fill=tk.X, padx=5)
entry.focus_set()

options_frame = tk.Frame(root)
options_frame.pack(fill=tk.X, padx=5, pady=4)

priority_var = tk.StringVar(value="MED")
tk.OptionMenu(options_frame, priority_var, "HIGH", "MED", "LOW")\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

duration_var = tk.StringVar(value="1h")
tk.OptionMenu(options_frame, duration_var, "0.5h", "1h", "1.5h", "2h")\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

def build_times():
    return [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]

time_var = tk.StringVar(value="09:00")
tk.OptionMenu(root, time_var, *build_times()).pack(fill=tk.X, padx=5)

tk.Button(root, text="Add Task", command=add_todo)\
    .pack(fill=tk.X, padx=5, pady=5)

# ---------- Keyboard ----------
root.bind("<Return>", add_todo)
root.bind("<Control-Up>", lambda e: bump_priority(-1))
root.bind("<Control-Down>", lambda e: bump_priority(1))
root.bind("<Control-l>", focus_list)
root.bind("<Control-n>", focus_entry)
root.bind("<Escape>", clear_entry)
root.bind("<F1>", show_help)

refresh()
root.mainloop()
