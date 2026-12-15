"""Billing methods from the original PAWgress application."""
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from decimal import Decimal, InvalidOperation
from database.storage import connect, bills, load
from features.common import label, button, money
from features.validation import ensure, required
from features.theme import BG, MINT

class BillingFeature:

    def billing(self):
        self.body = tk.Frame(self.root, bg=BG, padx=20, pady=15)
        self.body.pack(fill='both', expand=True)
        label(self.body, 'PAWgress • Local billing', 20, True)
        label(self.body, 'Trusted local operator only. Verify receipt independently.')
        tree = ttk.Treeview(self.body, columns=('Email', 'Service', 'Amount', 'Method', 'Status'), show='headings')
        tree.pack(fill='both', expand=True)
        for c in tree['columns']:
            tree.heading(c, text=c)
            tree.column(c, width=150)

        def refresh():
            tree.delete(*tree.get_children())
            for b in bills():
                tree.insert('', 'end', iid=str(b['id']), values=(b['email'], b['description'], money(b['amount_cents']), b['method'], b['status']))

        def create(v):
            try:
                amount = Decimal(v['Amount (PHP)']) * 100
            except InvalidOperation:
                raise ValueError('Enter a valid peso amount.')
            if not amount.is_finite() or amount != amount.to_integral_value() or (not 0 < amount <= 999999999):
                raise ValueError('Enter a positive amount with at most two decimal places.')
            with connect() as db:
                db.execute('INSERT INTO payments(email,description,pet_name,amount_cents) VALUES (?,?,?,?)', (v['Customer email'].lower(), required(v['Service']), v['Pet name'], int(amount)))
            refresh()

        def selected():
            ensure(tree.selection(), 'Select a bill first.')
            return int(tree.selection()[0])

        def verify():
            try:
                i = selected()
                if not messagebox.askyesno('Verify', 'Have you confirmed receipt of the full amount?'):
                    return
                with connect() as db:
                    if db.execute("UPDATE payments SET status='Paid',paid_at=CURRENT_TIMESTAMP WHERE id=? AND status='Pending'", (i,)).rowcount != 1:
                        raise ValueError('Only pending payments can be verified.')
                refresh()
            except (ValueError, sqlite3.Error) as e:
                messagebox.showerror('Cannot verify', str(e))

        def details():
            try:
                b = next((b for b in bills() if b['id'] == selected()))
                messagebox.showinfo('Payment information', f"{b['method']}\n{b['payment_details']}\nReference: {b['reference']}")
            except (ValueError, StopIteration, sqlite3.Error) as e:
                messagebox.showwarning('Select bill', str(e) or 'Bill unavailable.')
        button(self.body, 'Create bill', lambda: self.form('Create bill', [('Customer email', ('', list(load()))), ('Pet name', ''), ('Service', ''), ('Amount (PHP)', '')], create))
        button(self.body, 'View payment information', details, MINT)
        button(self.body, 'Confirm received payment', verify)
        button(self.body, 'Refresh bills', refresh, MINT)
        refresh()
