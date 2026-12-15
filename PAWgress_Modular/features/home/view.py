"""Home methods from the original PAWgress application."""
from datetime import datetime
from features.common import label, button, bar
from features.theme import NAVY, MINT

class HomeFeature:

    def render_home(self, p, tasks, done, percent):
        label(self.body, 'Welcome' + (', ' + self.data['owner'] if self.data['owner'] else ''), 12)
        bar(self.card(p['name'] + ' • Recovery journey', f"{p['condition'] or 'No condition recorded'}\nTherapy completion: {percent}%", NAVY), percent)
        button(self.card('Therapy activities', f'{done} of {len(tasks)} completed'), 'Open therapy', lambda: self.show('Therapy'))
        upcoming = sorted((a['when'] + ' ' + a['name'] for a in p['appointments'] if a['when'] >= datetime.now().isoformat(timespec='minutes')))
        button(self.card('Next appointment', upcoming[0].replace('T', ' ') if upcoming else 'No upcoming appointments'), 'Open schedule', lambda: self.show('Schedule'))
        button(self.body, 'Add personal care note', lambda: self.add_note(p), MINT)
