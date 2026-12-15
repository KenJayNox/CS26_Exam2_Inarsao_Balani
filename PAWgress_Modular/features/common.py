"""Shared Tkinter widgets, dialogs and formatting utilities."""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from features.theme import BG, NAVY, CORAL, MINT, WHITE

def money(cents):
    return f'₱{cents // 100:,}.{cents % 100:02d}'


def label(parent, text, size=11, bold=False, color=NAVY):
    tk.Label(parent, text=text, bg=parent['bg'], fg=color, font=('Segoe UI', size, 'bold' if bold else 'normal'), anchor='w', justify='left', wraplength=700).pack(fill='x', pady=3)


def button(parent, text, action, bg=NAVY):
    tk.Button(parent, text=text, command=action, bg=bg, fg=WHITE if bg == NAVY else NAVY, relief='flat', font=('Segoe UI', 10, 'bold'), cursor='hand2', pady=7, wraplength=700).pack(fill='x', pady=4)


def bar(parent, value):
    t = tk.Frame(parent, bg='#D5E1DB', height=9)
    t.pack(fill='x', pady=7)
    t.pack_propagate(False)
    if value:
        tk.Frame(t, bg=CORAL).place(relwidth=value / 100, relheight=1)


def age_parts(p):
    return divmod(round(float(p.get('age', 0) or 0) * 12) + int(p.get('age_months', 0)), 12)


class BaseGUI:

    def form(self, title, fields, action, parent=None, enabled=True):
        w = tk.Toplevel(parent or self.root)
        w.title(title)
        w.transient(parent or self.root)
        w.grab_set()
        f = tk.Frame(w, bg=BG, padx=20, pady=12)
        f.pack(fill='both', expand=True)
        label(f, title, 20, True)
        values = {}
        for name, initial in fields:
            if name == 'Age (years)':
                label(f, 'Age', 11, True)
                row = tk.Frame(f, bg=BG)
                row.pack(fill='x')
                row.columnconfigure((0, 1), weight=1, uniform='age')
            age_field = name in ('Age (years)', 'Age (months)')
            box = tk.Frame(row, bg=BG) if age_field else f
            if age_field:
                box.grid(row=0, column=int(name == 'Age (months)'), sticky='ew', padx=(6, 0) if name == 'Age (months)' else (0, 6))
            label(box, {'Age (years)': 'Years', 'Age (months)': 'Months'}.get(name, name), 10 if age_field else 11, not age_field)
            v = tk.StringVar(w, value=initial[0] if isinstance(initial, tuple) else initial)
            values[name] = v
            widget = ttk.Combobox(box, textvariable=v, values=initial[1], state='readonly', width=18 if age_field else 40) if isinstance(initial, tuple) else tk.Entry(box, textvariable=v, width=18 if age_field else 40, font=('Segoe UI', 12))
            widget.pack(fill='x', ipady=4)

        def submit():
            try:
                action({k: v.get().strip() for k, v in values.items()})
            except (ValueError, sqlite3.Error) as e:
                messagebox.showwarning('Check details', str(e), parent=w)
                return
            if w.winfo_exists():
                w.destroy()
        if enabled:
            button(f, 'Confirm' if parent else 'Save', submit)
        button(f, 'Cancel', w.destroy, MINT)
        w.bind('<Escape>', lambda e: w.destroy())
        w.bind('<Destroy>', lambda e: parent.grab_set() if parent and e.widget == w and parent.winfo_exists() else None)
        return w

    def card(self, title, detail='', bg=WHITE):
        f = tk.Frame(self.body, bg=bg, padx=14, pady=10)
        f.pack(fill='x', pady=5)
        label(f, title, 14, True, WHITE if bg == NAVY else NAVY)
        if detail:
            label(f, detail, color='#DCE6EA' if bg == NAVY else '#596D74')
        return f
