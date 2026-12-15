"""PAWgress application entry point and feature composition."""
import sys
import sqlite3
import tkinter as tk
from tkinter import messagebox
from database.storage import init, load
from features.common import BaseGUI
from features.theme import BG
from features.accounts.view import AccountFeature
from features.authentication.view import AuthenticationFeature
from features.dashboard.view import DashboardFeature
from features.pets.view import PetFeature
from features.home.view import HomeFeature
from features.therapy.view import TherapyFeature
from features.appointments.view import AppointmentFeature
from features.records.view import RecordFeature
from features.notifications.view import NotificationFeature
from features.progress.view import ProgressFeature
from features.payments.view import PaymentFeature
from features.billing.view import BillingFeature

class App(BaseGUI, AccountFeature, AuthenticationFeature, DashboardFeature, PetFeature, HomeFeature, TherapyFeature, AppointmentFeature, RecordFeature, NotificationFeature, ProgressFeature, PaymentFeature, BillingFeature):

    def __init__(self, billing=False):
        init()
        self.accounts = load()
        self.data = {'owner': '', 'email': '', 'pets': [], 'active': 0}
        self.root = tk.Tk()
        self.root.title('PAWgress | Pet Rehabilitation')
        self.root.state('zoomed') if sys.platform == 'win32' else self.root.attributes('-zoomed', True) if sys.platform.startswith('linux') else self.root.geometry('1000x750')
        self.root.minsize(410, 480)
        self.root.configure(bg=BG)
        if billing:
            self.billing()
            return
        self.build_dashboard()
        self.root.bind('<MouseWheel>', lambda e: self.canvas.yview_scroll(-int(e.delta / 120), 'units') if self.app.winfo_ismapped() else None)
        self.auth()


if __name__ == '__main__':
    try:
        App('--billing' in sys.argv).root.mainloop()
    except (sqlite3.Error, OSError) as e:
        messagebox.showerror('PAWgress startup failed', str(e))
