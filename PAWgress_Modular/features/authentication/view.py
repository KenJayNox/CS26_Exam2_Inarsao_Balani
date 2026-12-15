"""Authentication methods from the original PAWgress application."""
import tkinter as tk
from tkinter import messagebox
import sqlite3
import secrets
import hmac
from database.storage import load, save_account
from features.common import label, button
from features.theme import BG, WHITE, NAVY, MINT
from features.validation import digest

class AuthenticationFeature:

    def auth(self, create=False):
        self.login_screen.pack(fill='both', expand=True)
        for child in self.login_screen.winfo_children():
            child.destroy()
        f = tk.Frame(self.login_screen, bg=WHITE, padx=36, pady=25)
        f.place(relx=0.5, rely=0.5, anchor='center', width=420)
        label(f, '🐾 PAWgress', 25, True)
        label(f, 'Create Pet Owner Account' if create else 'Pet Owner Sign In', 12)
        values = {}
        for name in ['Full Name', 'Email Address', 'Password', 'Confirm Password'] if create else ['Email Address', 'Password']:
            label(f, name)
            v = tk.StringVar()
            values[name] = v
            tk.Entry(f, textvariable=v, show='•' if 'Password' in name else '', font=('Segoe UI', 12), bg=BG, fg=NAVY).pack(fill='x', ipady=7)

        def submit():
            email = values['Email Address'].get().strip().lower()
            pw = values['Password'].get()
            record = load().get(email)
            if create:
                owner = values['Full Name'].get().strip()
                if not owner or '@' not in email or '.' not in email.split('@')[-1] or (len(pw) < 8) or (pw != values['Confirm Password'].get()):
                    return messagebox.showwarning('Check details', 'Enter a name, valid email and matching passwords of at least 8 characters.')
                if record:
                    return messagebox.showwarning('Account exists', 'Please sign in instead.')
                salt = secrets.token_hex(16)
                record = dict(salt=salt, password=digest(pw, salt), data=dict(owner=owner, email=email, pets=[], active=0))
                try:
                    save_account(email, record)
                except sqlite3.Error as e:
                    return messagebox.showerror('Save failed', str(e))
                return self.auth()
            if not record or not hmac.compare_digest(record['password'], digest(pw, record['salt'])):
                return messagebox.showerror('Sign in failed', 'Incorrect email or password.')
            self.accounts[email] = record
            self.data = record['data']
            self.login_screen.pack_forget()
            self.app.pack(fill='both', expand=True)
            self.show('Home')
        button(f, 'Create Account' if create else 'Sign In', submit)
        button(f, 'Sign In instead' if create else 'Create Account', lambda: self.auth(not create), MINT)

    def logout(self):
        self.data = {'owner': '', 'email': '', 'pets': [], 'active': 0}
        self.app.pack_forget()
        self.auth()
