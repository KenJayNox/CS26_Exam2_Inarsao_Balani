"""Therapy methods from the original PAWgress application."""
from features.common import label, button, bar
from features.theme import NAVY, MINT, WHITE

class TherapyFeature:

    def toggle(self, t):
        t['done'] = not t['done']
        self.save()

    def render_therapy(self, p, tasks, done, percent):
        bar(self.card(f'{percent}% completed', f'{done} of {len(tasks)} recorded activities', NAVY), percent)
        label(self.body, 'View the recorded therapy plan and track activity completion.')
        for t in tasks:
            f = self.card(t['name'], t['detail'] + '\n' + t['instructions'], MINT if t['done'] else WHITE)
            button(f, 'Undo completion' if t['done'] else 'Mark completed', lambda t=t: self.toggle(t))
        if not tasks:
            self.card('No therapy plan available', 'No prescribed activities have been recorded for this pet yet.')
