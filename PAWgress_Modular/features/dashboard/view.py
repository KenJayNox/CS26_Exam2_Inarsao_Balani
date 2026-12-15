"""Dashboard methods from the original PAWgress application."""
import tkinter as tk
from tkinter import ttk
from features.common import label, button
from features.theme import BG, NAVY, MINT, WHITE

class DashboardFeature:

    def show(self, name):
        self.page = name
        p = self.pet()
        for w in self.body.winfo_children():
            w.destroy()
        self.title.config(text={'Home': 'PAWgress', 'Therapy': 'Therapy plan', 'Progress': 'Recovery progress', 'Schedule': 'Schedule', 'Payments': 'Payments', 'Profile': 'Profile'}[name])
        self.canvas.yview_moveto(0)
        for n, b in self.nav.items():
            b.config(bg=MINT if n == name else WHITE)
        if name == 'Profile':
            return self.render_profile()
        if name == 'Payments':
            return self.render_payments()
        if not p:
            self.card('Welcome to PAWgress', 'Add your first pet to begin tracking rehabilitation.', MINT)
            button(self.body, '+ Add pet', self.edit_pet)
            return
        label(self.body, 'Active pet: ' + p['name'], 11, True)
        button(self.body, 'Switch / manage pets', lambda: self.show('Profile'), MINT)
        tasks = p['tasks']
        done = sum((t['done'] for t in tasks))
        percent = round(100 * done / len(tasks)) if tasks else 0
        {'Home': self.render_home, 'Therapy': self.render_therapy, 'Progress': self.render_progress, 'Schedule': self.render_appointments}[name](p, tasks, done, percent)

    def build_dashboard(self):
        self.app = tk.Frame(self.root, bg=BG)
        header = tk.Frame(self.app, bg=BG, padx=14, pady=10)
        header.pack(fill='x')
        self.title = tk.Label(header, bg=BG, fg=NAVY, font=('Segoe UI', 17, 'bold'))
        self.title.pack(side='left', expand=True, anchor='w')
        for text, action in [('My notes', self.notes), ('Alerts', self.alerts)]:
            tk.Button(header, text=text, command=action, bg=WHITE, fg=NAVY, relief='flat', pady=7).pack(side='left', padx=2)
        footer = tk.Frame(self.app, bg=WHITE, pady=8)
        footer.pack(side='bottom', fill='x')
        self.nav = {}
        for name in ['Home', 'Therapy', 'Progress', 'Schedule', 'Payments', 'Profile']:
            b = tk.Button(footer, text=name, command=lambda n=name: self.show(n), relief='flat', fg=NAVY, pady=9, width=1)
            b.pack(side='left', fill='x', expand=True)
            self.nav[name] = b
        self.canvas = tk.Canvas(self.app, bg=BG, highlightthickness=0)
        scroll = ttk.Scrollbar(self.app, command=self.canvas.yview)
        scroll.pack(side='right', fill='y')
        self.canvas.pack(fill='both', expand=True)
        self.canvas.config(yscrollcommand=scroll.set)
        self.body = tk.Frame(self.canvas, bg=BG, padx=16, pady=8)
        window = self.canvas.create_window((0, 0), window=self.body, anchor='nw')
        self.body.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.bind('<Configure>', lambda e: (self.canvas.itemconfigure(window, width=min(e.width, 1000)), self.canvas.coords(window, max(0, (e.width - 1000) / 2), 0)))
        self.login_screen = tk.Frame(self.root, bg=BG)
