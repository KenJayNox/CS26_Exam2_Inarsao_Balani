"""Notifications methods from the original PAWgress application."""
from datetime import datetime
from tkinter import messagebox

class NotificationFeature:

    def alerts(self):
        p = self.pet()
        lines = []
        lines = [a['when'].replace('T', ' ') + ' • ' + a['name'] for a in p['appointments'] if a['when'] >= datetime.now().isoformat(timespec='minutes')] if p else []
        if p and any((not t['done'] for t in p['tasks'])):
            lines.append('Therapy activities pending.')
        messagebox.showinfo('Reminders', '\n'.join(lines) or 'No pending reminders.')
