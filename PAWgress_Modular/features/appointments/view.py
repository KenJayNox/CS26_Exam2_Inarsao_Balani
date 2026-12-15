"""Appointments methods from the original PAWgress application."""
from datetime import date
from features.common import label
from features.theme import SAND

class AppointmentFeature:

    def render_appointments(self, p, tasks, done, percent):
        label(self.body, date.today().strftime('%B %d, %Y'), 16, True)
        for a in sorted(p['appointments'], key=lambda x: x['when']):
            self.card(a['name'], a['when'].replace('T', ' ') + '\n' + a['clinic'], SAND)
        if not p['appointments']:
            self.card('No appointments yet')
        label(self.body, 'View recorded appointments. Contact your clinic to book or reschedule.')
