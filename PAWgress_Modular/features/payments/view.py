"""Payments methods from the original PAWgress application."""
import json
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from database.storage import bills, demo_bill, choose_payment
from features.payments.methods import METHODS
from features.common import money, label, button
from features.theme import BG, NAVY, MINT, SAND, WHITE

class PaymentFeature:

    def render_payments(self):
        if not self.data['pets']:
            self.card('No pet registered', 'Add a pet first to view payment information.', MINT)
            button(self.body, '+ Add pet', self.edit_pet)
            return
        try:
            email = self.data['email']
            demo_bill(email)
            records = bills(email)
        except sqlite3.Error as e:
            self.card('Unable to load payments', str(e), SAND)
            return
        due = sum((b['amount_cents'] for b in records if b['status'] != 'Paid'))
        label(self.card('Total amount to pay', 'Includes unpaid and pending bills.', NAVY), money(due), 26, True, WHITE)
        label(self.body, 'Payment options', 16, True)
        button(self.body, 'Pay Now', lambda: self.pay([b for b in records if b['status'] != 'Paid']))
        if not records:
            self.card('No bills yet', 'Your charges will appear here once recorded by the clinic.', MINT)
        for b in records:
            f = self.card(b['description'], f"Bill #{b['id']} · {b['status']} · {b['method'] or 'No method'}\n{b['reference']}", MINT if b['status'] == 'Paid' else WHITE)
            label(f, money(b['amount_cents']), 19, True)
            if b['status'] != 'Paid':
                button(f, 'Change payment option' if b['status'] == 'Pending' else 'Pay Now', lambda b=b: self.pay([b]))

    def pay(self, records):
        w = tk.Toplevel(self.root)
        w.title('Choose payment method')
        w.transient(self.root)
        w.grab_set()
        f = tk.Frame(w, bg=BG, padx=20, pady=15)
        f.pack(fill='both', expand=True)
        label(f, 'Choose payment method', 20, True)
        options = {f"#{b['id']} {b['description']} — {money(b['amount_cents'])}": b for b in records}
        selected = tk.StringVar(w, value=next(iter(options), 'No outstanding bills'))
        ttk.Combobox(f, textvariable=selected, values=list(options) or ['No outstanding bills'], state='readonly', width=48).pack(fill='x')

        def method(m):
            b = options.get(selected.get())
            details = json.loads(b['payment_details'] or '{}') if b and b['method'] == m else {}
            details['reference'] = b['reference'] if b and b['method'] == m else ''

            def submit(v):
                choose_payment(self.data['email'], b['id'], m, v)
                self.root.after_idle(lambda: (w.destroy(), self.show('Payments'), messagebox.showinfo('Payment saved', 'Awaiting clinic confirmation.')))
            self.form(m + ' payment information — ' + money(b['amount_cents'] if b else 0), [(title, details.get(key, '')) for key, title in METHODS[m].fields], submit, w, bool(b))
        for m in METHODS:
            button(f, m, lambda m=m: method(m))
        label(f, 'Pay externally using clinic instructions. Enter receipt information only.' if records else 'Preview only. No payment is required. Do not enter real information.')
        button(f, 'Cancel', w.destroy, MINT)
