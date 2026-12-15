"""Pets methods from the original PAWgress application."""
from tkinter import messagebox
from features.common import age_parts
from features.validation import required

class PetFeature:

    def pet(self):
        return self.data['pets'][self.data['active']] if self.data['pets'] else None

    def edit_pet(self, existing=None):
        p = existing or {}
        years, months = age_parts(p)
        species = p.get('species', '').title()

        def update(v):
            name = required(v['Pet name'])
            age = int(v['Age (years)'])
            months = int(v['Age (months)'])
            species = required(v['Species'])
            if not 0 <= age <= 100 or not 0 <= months <= 11 or species not in ('Cat', 'Dog'):
                raise ValueError('Select Cat or Dog and enter a valid age (0–100 years, 0–11 months).')
            info = dict(name=name, species=species, breed=v['Breed'], age=str(age), age_months=months, condition=v['Condition'])
            if existing is None:
                self.data['pets'].append(dict(info, tasks=[], logs={}, appointments=[], notes=[], medication='', med_days=[]))
                self.data['active'] = len(self.data['pets']) - 1
            else:
                existing.update(info)
            self.save('Home')
        self.form('Add pet' if existing is None else 'Edit pet', [('Pet name', p.get('name', '')), ('Species', (species if species in ('Cat', 'Dog') else '', ['Cat', 'Dog'])), ('Breed', p.get('breed', '')), ('Age (years)', str(years)), ('Age (months)', (str(months), [str(i) for i in range(12)])), ('Condition', p.get('condition', ''))], update)

    def select(self, i):
        self.data['active'] = i
        self.save('Home')

    def remove(self, items, i):
        if messagebox.askyesno('Confirm removal', 'Delete this item and its associated data?'):
            items.pop(i)
            self.data['active'] = max(0, min(self.data['active'] - (i < self.data['active']), len(items) - 1))
            self.save()
