"""Progress methods from the original PAWgress application."""
from features.common import label, button, bar
from features.theme import MINT

class ProgressFeature:

    def render_progress(self, p, tasks, done, percent):
        bar(self.card(f'Therapy completion: {percent}%', f'{done} of {len(tasks)} activities. Not a clinical recovery score.', MINT), percent)
        label(self.body, 'Wellness history', 16, True)
        if not p['logs']:
            self.card('No wellness records yet', 'Existing wellness records will appear here when available.')
        for day, v in sorted(p['logs'].items(), reverse=True):
            f = self.card(day, v['Mood'] + ' · ' + v['Mobility'] + '\n' + v['Notes'])
            label(f, 'Energy: ' + v['Energy'] + '/10')
            bar(f, int(v['Energy']) * 10)
            label(f, 'Appetite: ' + v['Appetite'] + '/10')
            bar(f, int(v['Appetite']) * 10)
        button(self.body, 'View care notes', self.notes, MINT)
