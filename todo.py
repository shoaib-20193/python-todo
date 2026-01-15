import tkinter as tk
import time, json, os

FILE = "todos.txt"
DAY = 86400

PRIORITY_MAP = {1: "HIGH", 2: "MED", 3: "LOW"}
PRIORITY_REV = {"HIGH": 1, "MED": 2, "LOW": 3}

# ---------- Data ----------
def load_todos():
    todos = []
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            for line in f:
                t = json.loads(line)
                if time.time() - t["created"] < DAY:
                    todos.append(t)
    save_todos(todos)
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
        display = (
            f'[{PRIORITY_MAP[t["priority"]]}] '
            f'{t["text"]} '
            f'({t["duration"]}) '
            f'@ {t["planned"]}'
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

def delete_todo(event=None):
    sel = listbox.curselection()
    if not sel:
        return
    todos.pop(sel[0])
    save_todos(todos)
    refresh()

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

# ---------- Help ----------
def show_help(event=None):
    help_win = tk.Toplevel(root)
    help_win.title("Help / Key Bindings")
    help_win.geometry("380x360")
    help_win.resizable(False, False)
    help_win.transient(root)
    help_win.grab_set()

    text = tk.Text(help_win, wrap="word", height=20, width=45)
    text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    help_text = """
DAILY TODO — KEYBOARD GUIDE

GENERAL
F1            Open this help
Tab / Shift+Tab  Navigate controls
Esc           Clear input / Close help

TASK CREATION
Type text     Task description
Enter         Add task
Ctrl+N        Focus task entry

TASK LIST
Ctrl+L        Focus task list
Up / Down     Move selection
Delete        Delete selected task

PRIORITY
Ctrl+Up       Increase priority
Ctrl+Down     Decrease priority

RULES
• Tasks auto-expire after 24 hours
• Time slots are half-hour based
• Durations are fixed blocks
• Priority order: HIGH → MED → LOW
"""

    text.insert("1.0", help_text.strip())
    text.config(state="disabled")

    help_win.bind("<Escape>", lambda e: help_win.destroy())
    help_win.focus_set()

# ---------- App ----------
todos = load_todos()

root = tk.Tk()
root.title("Daily Todo")
root.geometry("420x480")
root.resizable(False, False)

# Help button (top, first focusable)
help_btn = tk.Button(root, text="Help (F1)", command=show_help)
help_btn.pack(fill=tk.X, padx=5, pady=(5,2))

listbox = tk.Listbox(root)
listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

entry = tk.Entry(root)
entry.pack(fill=tk.X, padx=5)
entry.focus_set()

options_frame = tk.Frame(root)
options_frame.pack(fill=tk.X, padx=5, pady=4)

# Priority
priority_var = tk.StringVar(value="MED")
tk.OptionMenu(options_frame, priority_var, "HIGH", "MED", "LOW")\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

# Duration
duration_var = tk.StringVar(value="1h")
tk.OptionMenu(options_frame, duration_var, "0.5h", "1h", "1.5h", "2h")\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

# Time of day (half-hour slots)
def build_times():
    return [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]

time_var = tk.StringVar(value="09:00")
tk.OptionMenu(root, time_var, *build_times()).pack(fill=tk.X, padx=5)

btn_frame = tk.Frame(root)
btn_frame.pack(fill=tk.X, pady=5)

tk.Button(btn_frame, text="Add", command=add_todo)\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

tk.Button(btn_frame, text="Delete", command=delete_todo)\
    .pack(side=tk.LEFT, expand=True, fill=tk.X)

# ---------- Keyboard bindings ----------
root.bind("<Return>", add_todo)
root.bind("<Delete>", delete_todo)
root.bind("<Control-Up>", lambda e: bump_priority(-1))
root.bind("<Control-Down>", lambda e: bump_priority(1))
root.bind("<Control-l>", focus_list)
root.bind("<Control-n>", focus_entry)
root.bind("<Escape>", clear_entry)
root.bind("<F1>", show_help)

refresh()
root.mainloop()
