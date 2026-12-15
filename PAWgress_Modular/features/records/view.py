"""Records methods from the original PAWgress application."""
from datetime import date
from tkinter import messagebox
from features.validation import required

class RecordFeature:

    def add_note(self, p):

        def update(v):
            p['notes'].append({'date': str(date.today()), 'author': self.data['owner'], 'text': required(v['Care note'])})
            self.save()
        self.form('Add personal care note', [('Care note', '')], update)

    def notes(self):
        p = self.pet()
        messagebox.showinfo('Personal care notes', '\n\n'.join((n['date'] + ' • ' + n['author'] + '\n' + n['text'] for n in p['notes'])) if p and p['notes'] else 'No personal notes yet. Add one from Home.')
