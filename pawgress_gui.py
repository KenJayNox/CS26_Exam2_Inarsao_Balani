import tkinter as tk, sqlite3, json, hashlib, secrets, hmac, sys; from tkinter import ttk, messagebox; from pathlib import Path; from datetime import date, datetime; from decimal import Decimal, InvalidOperation; from abc import ABC, abstractmethod
BG, NAVY, CORAL, MINT, SAND, WHITE = '#F9F6EE','#203D55','#F3957E','#E6F2EC','#F1E6D2','#FFFFFF'
DEFAULT_CENTS = 150000
def money(cents): return f'₱{cents//100:,}.{cents%100:02d}'
def digest(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),600000).hex()
def ensure(condition, message):
    if not condition: raise ValueError(message)
def required(value): ensure(value,'Please complete all required fields.'); return value
def connect(): path=Path(__file__).parent/'database'/'pawgress.db'; path.parent.mkdir(exist_ok=True); db=sqlite3.connect(path); db.row_factory=sqlite3.Row; db.execute('PRAGMA foreign_keys=ON'); return db
def init():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS accounts(email TEXT PRIMARY KEY,record TEXT NOT NULL)')
        db.execute("CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT,email TEXT NOT NULL REFERENCES accounts(email),description TEXT NOT NULL,pet_name TEXT NOT NULL DEFAULT '',amount_cents INTEGER NOT NULL CHECK(amount_cents>0),method TEXT CHECK(method IN ('Cash','GCash','Bank Transfer','Card')),reference TEXT NOT NULL DEFAULT '',status TEXT NOT NULL DEFAULT 'Unpaid' CHECK(status IN ('Unpaid','Pending','Paid')),created_at TEXT DEFAULT CURRENT_TIMESTAMP,paid_at TEXT,payment_details TEXT NOT NULL DEFAULT '{}')")
        if 'payment_details' not in {r[1] for r in db.execute('PRAGMA table_info(payments)')}: db.execute("ALTER TABLE payments ADD COLUMN payment_details TEXT NOT NULL DEFAULT '{}'")
def load():
    with connect() as db: return {r['email']:json.loads(r['record']) for r in db.execute('SELECT * FROM accounts')}
def save_account(email,record):
    with connect() as db: db.execute('INSERT INTO accounts VALUES (?,?) ON CONFLICT(email) DO UPDATE SET record=excluded.record',(email,json.dumps(record)))
def bills(email=None):
    with connect() as db: return [dict(r) for r in db.execute('SELECT * FROM payments'+(' WHERE email=?' if email is not None else '')+' ORDER BY id DESC', (email,) if email is not None else ())]
def demo_bill(email):
    with connect() as db:
        db.execute('BEGIN IMMEDIATE'); account=db.execute('SELECT record FROM accounts WHERE email=?',(email,)).fetchone(); pets=json.loads(account['record'])['data']['pets'] if account else []
        if pets and DEFAULT_CENTS and not db.execute('SELECT 1 FROM payments WHERE email=?',(email,)).fetchone(): db.execute('INSERT INTO payments(email,description,pet_name,amount_cents) VALUES (?,?,?,?)',(email,'Demo rehabilitation session',pets[0]['name'],DEFAULT_CENTS))
class PaymentMethod(ABC):
    def __init__(self, fields): self.__fields=tuple(fields)
    fields=property(lambda self:self.__fields)
    @abstractmethod
    def validate(self, values):
        details={key:required(values.get(title,'').strip()) for key,title in self.__fields}
        ensure(all(len(v)<=100 for v in details.values()),'Maximum 100 characters per field.'); return details
class CashPayment(PaymentMethod):
    def validate(self, values): return super().validate(values)
class GCashPayment(PaymentMethod):
    def validate(self, values):
        details=super().validate(values)
        ensure(len(details['last4'])==4 and details['last4'].isascii() and details['last4'].isdigit(),'Enter exactly four numeric digits.'); return details
METHODS = {'Cash': CashPayment([('payer_name','Payer name')]), 'GCash': GCashPayment([('payer_name','GCash sender name'),('last4','Mobile number (last 4 digits)'),('reference','GCash transaction reference')])}
def choose_payment(email,bill_id,method,values):
    ensure(method in METHODS,'Choose Cash or GCash.'); details=METHODS[method].validate(values)
    with connect() as db:
        if db.execute("UPDATE payments SET method=?,reference=?,payment_details=?,status='Pending' WHERE id=? AND email=? AND status!='Paid'",(method,details.pop('reference',''),json.dumps(details),bill_id,email)).rowcount!=1: raise ValueError('Bill is no longer payable.')
def label(parent, text, size=11, bold=False, color=NAVY): tk.Label(parent, text=text, bg=parent['bg'], fg=color, font=('Segoe UI',size,'bold' if bold else 'normal'), anchor='w', justify='left', wraplength=700).pack(fill='x',pady=3)
def button(parent, text, action, bg=NAVY): tk.Button(parent,text=text,command=action,bg=bg,fg=WHITE if bg==NAVY else NAVY,relief='flat',font=('Segoe UI',10,'bold'),cursor='hand2',pady=7,wraplength=700).pack(fill='x',pady=4)
def bar(parent, value):
    t=tk.Frame(parent,bg='#D5E1DB',height=9); t.pack(fill='x',pady=7); t.pack_propagate(False)
    if value: tk.Frame(t,bg=CORAL).place(relwidth=value/100,relheight=1)
def age_parts(p): return divmod(round(float(p.get('age',0) or 0)*12)+int(p.get('age_months',0)),12)
class BaseGUI:
    def form(self,title,fields,action,parent=None,enabled=True):
        w=tk.Toplevel(parent or self.root); w.title(title); w.transient(parent or self.root); w.grab_set(); f=tk.Frame(w,bg=BG,padx=20,pady=12); f.pack(fill='both',expand=True); label(f,title,20,True); values={}
        for name,initial in fields:
            if name=='Age (years)': label(f,'Age',11,True); row=tk.Frame(f,bg=BG); row.pack(fill='x'); row.columnconfigure((0,1),weight=1,uniform='age')
            age_field=name in ('Age (years)','Age (months)'); box=tk.Frame(row,bg=BG) if age_field else f
            if age_field: box.grid(row=0,column=int(name=='Age (months)'),sticky='ew',padx=(6,0) if name=='Age (months)' else (0,6))
            label(box,{'Age (years)':'Years','Age (months)':'Months'}.get(name,name),10 if age_field else 11,not age_field); v=tk.StringVar(w,value=initial[0] if isinstance(initial,tuple) else initial); values[name]=v; widget=ttk.Combobox(box,textvariable=v,values=initial[1],state='readonly',width=18 if age_field else 40) if isinstance(initial,tuple) else tk.Entry(box,textvariable=v,width=18 if age_field else 40,font=('Segoe UI',12)); widget.pack(fill='x',ipady=4)
        def submit():
            try: action({k:v.get().strip() for k,v in values.items()})
            except (ValueError,sqlite3.Error) as e: messagebox.showwarning('Check details',str(e),parent=w); return
            if w.winfo_exists(): w.destroy()
        if enabled: button(f,'Confirm' if parent else 'Save',submit)
        button(f,'Cancel',w.destroy,MINT); w.bind('<Escape>',lambda e:w.destroy()); w.bind('<Destroy>',lambda e: parent.grab_set() if parent and e.widget==w and parent.winfo_exists() else None); return w
    def card(self, title, detail='', bg=WHITE):
        f=tk.Frame(self.body,bg=bg,padx=14,pady=10); f.pack(fill='x',pady=5); label(f,title,14,True,WHITE if bg==NAVY else NAVY)
        if detail: label(f,detail,color='#DCE6EA' if bg==NAVY else '#596D74')
        return f
class App(BaseGUI):
    def __init__(self,billing=False):
        init(); self.accounts=load(); self.data={'owner':'','email':'','pets':[],'active':0}; self.root=tk.Tk(); self.root.title('PAWgress | Pet Rehabilitation'); self.root.state('zoomed') if sys.platform=='win32' else self.root.attributes('-zoomed',True) if sys.platform.startswith('linux') else self.root.geometry('1000x750'); self.root.minsize(410,480); self.root.configure(bg=BG)
        if billing: self.billing(); return
        self.build_dashboard(); self.root.bind('<MouseWheel>',lambda e:self.canvas.yview_scroll(-int(e.delta/120),'units') if self.app.winfo_ismapped() else None); self.auth()
    def save(self,target=None):
        try: save_account(self.data['email'],self.accounts[self.data['email']])
        except sqlite3.Error as e: messagebox.showerror('Save failed',f'Changes remain in memory only. {e}'); return
        self.show(target or self.page)
    def auth(self,create=False):
        self.login_screen.pack(fill='both',expand=True)
        for child in self.login_screen.winfo_children(): child.destroy()
        f=tk.Frame(self.login_screen,bg=WHITE,padx=36,pady=25); f.place(relx=.5,rely=.5,anchor='center',width=420); label(f,'🐾 PAWgress',25,True); label(f,'Create Pet Owner Account' if create else 'Pet Owner Sign In',12); values={}
        for name in (['Full Name','Email Address','Password','Confirm Password'] if create else ['Email Address','Password']): label(f,name); v=tk.StringVar(); values[name]=v; tk.Entry(f,textvariable=v,show='•' if 'Password' in name else '',font=('Segoe UI',12),bg=BG,fg=NAVY).pack(fill='x',ipady=7)
        def submit():
            email=values['Email Address'].get().strip().lower(); pw=values['Password'].get(); record=load().get(email)
            if create:
                owner=values['Full Name'].get().strip()
                if not owner or '@' not in email or '.' not in email.split('@')[-1] or len(pw)<8 or pw!=values['Confirm Password'].get(): return messagebox.showwarning('Check details','Enter a name, valid email and matching passwords of at least 8 characters.')
                if record: return messagebox.showwarning('Account exists','Please sign in instead.')
                salt=secrets.token_hex(16); record=dict(salt=salt,password=digest(pw,salt),data=dict(owner=owner,email=email,pets=[],active=0))
                try: save_account(email,record)
                except sqlite3.Error as e: return messagebox.showerror('Save failed',str(e))
                return self.auth()
            if not record or not hmac.compare_digest(record['password'],digest(pw,record['salt'])): return messagebox.showerror('Sign in failed','Incorrect email or password.')
            self.accounts[email]=record; self.data=record['data']; self.login_screen.pack_forget(); self.app.pack(fill='both',expand=True); self.show('Home')
        button(f,'Create Account' if create else 'Sign In',submit); button(f,'Sign In instead' if create else 'Create Account',lambda:self.auth(not create),MINT)
    def show(self, name):
        self.page=name; p=self.pet()
        for w in self.body.winfo_children(): w.destroy()
        self.title.config(text={'Home':'PAWgress','Therapy':'Therapy plan','Progress':'Recovery progress','Schedule':'Schedule','Payments':'Payments','Profile':'Profile'}[name]); self.canvas.yview_moveto(0)
        for n,b in self.nav.items(): b.config(bg=MINT if n==name else WHITE)
        if name=='Profile': return self.render_profile()
        if name=='Payments': return self.render_payments()
        if not p: self.card('Welcome to PAWgress','Add your first pet to begin tracking rehabilitation.',MINT); button(self.body,'+ Add pet',self.edit_pet); return
        label(self.body,'Active pet: '+p['name'],11,True); button(self.body,'Switch / manage pets',lambda:self.show('Profile'),MINT); tasks=p['tasks']; done=sum(t['done'] for t in tasks); percent=round(100*done/len(tasks)) if tasks else 0; {'Home':self.render_home,'Therapy':self.render_therapy,'Progress':self.render_progress,'Schedule':self.render_appointments}[name](p,tasks,done,percent)
    def build_dashboard(self):
        self.app=tk.Frame(self.root,bg=BG); header=tk.Frame(self.app,bg=BG,padx=14,pady=10); header.pack(fill='x'); self.title=tk.Label(header,bg=BG,fg=NAVY,font=('Segoe UI',17,'bold')); self.title.pack(side='left',expand=True,anchor='w')
        for text,action in [('My notes',self.notes),('Alerts',self.alerts)]: tk.Button(header,text=text,command=action,bg=WHITE,fg=NAVY,relief='flat',pady=7).pack(side='left',padx=2)
        footer=tk.Frame(self.app,bg=WHITE,pady=8); footer.pack(side='bottom',fill='x'); self.nav={}
        for name in ['Home','Therapy','Progress','Schedule','Payments','Profile']: b=tk.Button(footer,text=name,command=lambda n=name:self.show(n),relief='flat',fg=NAVY,pady=9,width=1); b.pack(side='left',fill='x',expand=True); self.nav[name]=b
        self.canvas=tk.Canvas(self.app,bg=BG,highlightthickness=0); scroll=ttk.Scrollbar(self.app,command=self.canvas.yview); scroll.pack(side='right',fill='y'); self.canvas.pack(fill='both',expand=True); self.canvas.config(yscrollcommand=scroll.set); self.body=tk.Frame(self.canvas,bg=BG,padx=16,pady=8); window=self.canvas.create_window((0,0),window=self.body,anchor='nw'); self.body.bind('<Configure>',lambda e:self.canvas.configure(scrollregion=self.canvas.bbox('all'))); self.canvas.bind('<Configure>',lambda e:(self.canvas.itemconfigure(window,width=min(e.width,1000)),self.canvas.coords(window,max(0,(e.width-1000)/2),0))); self.login_screen = tk.Frame(self.root,bg=BG)
    def logout(self): self.data={'owner':'','email':'','pets':[],'active':0}; self.app.pack_forget(); self.auth()
    def pet(self): return self.data['pets'][self.data['active']] if self.data['pets'] else None
    def edit_pet(self, existing=None):
        p=existing or {}; years,months=age_parts(p); species=p.get('species','').title()
        def update(v):
            name=required(v['Pet name']); age=int(v['Age (years)']); months=int(v['Age (months)']); species=required(v['Species'])
            if not 0<=age<=100 or not 0<=months<=11 or species not in ('Cat','Dog'): raise ValueError('Select Cat or Dog and enter a valid age (0–100 years, 0–11 months).')
            info=dict(name=name,species=species,breed=v['Breed'],age=str(age),age_months=months,condition=v['Condition'])
            if existing is None: self.data['pets'].append(dict(info,tasks=[],logs={},appointments=[],notes=[],medication='',med_days=[])); self.data['active']=len(self.data['pets'])-1
            else: existing.update(info)
            self.save('Home')
        self.form('Add pet' if existing is None else 'Edit pet',[('Pet name',p.get('name','')),('Species',(species if species in ('Cat','Dog') else '', ['Cat','Dog'])),('Breed',p.get('breed','')),('Age (years)',str(years)),('Age (months)',(str(months),[str(i) for i in range(12)])),('Condition',p.get('condition',''))],update)
    def select(self, i): self.data['active']=i; self.save('Home')
    def remove(self, items,i):
        if messagebox.askyesno('Confirm removal','Delete this item and its associated data?'): items.pop(i); self.data['active']=max(0,min(self.data['active']-(i<self.data['active']),len(items)-1)); self.save()
    def edit_owner(self):
        def update(v): self.data.update(owner=required(v['Name'])); self.save('Profile')
        self.form('Edit account',[('Name',self.data['owner'])],update)
    def render_profile(self):
        button(self.card(self.data['owner'] or 'Your account',self.data['email'] or 'No account details yet',SAND),'Edit account',self.edit_owner); label(self.body,'Your pets',16,True)
        for i,x in enumerate(self.data['pets']): f=self.card(x['name']+(' • Active' if i==self.data['active'] else ''),f"{x['species']} · {x['breed']} · {age_parts(x)[0]} yr · {age_parts(x)[1]} mo",MINT); button(f,'Select pet',lambda i=i:self.select(i),WHITE); button(f,'Edit',lambda x=x:self.edit_pet(x),WHITE); button(f,'Remove',lambda i=i:self.remove(self.data['pets'],i),SAND)
        button(self.body,'+ Add pet',self.edit_pet); button(self.body,'Log out',self.logout,SAND); return
    def render_home(self, p, tasks, done, percent): label(self.body,'Welcome'+(', '+self.data['owner'] if self.data['owner'] else ''),12); bar(self.card(p['name']+' • Recovery journey',f"{p['condition'] or 'No condition recorded'}\nTherapy completion: {percent}%",NAVY),percent); button(self.card('Therapy activities',f'{done} of {len(tasks)} completed'),'Open therapy',lambda:self.show('Therapy')); upcoming=sorted(a['when']+' '+a['name'] for a in p['appointments'] if a['when']>=datetime.now().isoformat(timespec='minutes')); button(self.card('Next appointment',upcoming[0].replace('T',' ') if upcoming else 'No upcoming appointments'),'Open schedule',lambda:self.show('Schedule')); button(self.body,'Add personal care note',lambda:self.add_note(p),MINT)
    def toggle(self, t): t['done']=not t['done']; self.save()
    def render_therapy(self, p, tasks, done, percent):
        bar(self.card(f'{percent}% completed',f'{done} of {len(tasks)} recorded activities',NAVY),percent); label(self.body,'View the recorded therapy plan and track activity completion.')
        for t in tasks: f=self.card(t['name'],t['detail']+'\n'+t['instructions'],MINT if t['done'] else WHITE); button(f,'Undo completion' if t['done'] else 'Mark completed',lambda t=t:self.toggle(t))
        if not tasks: self.card('No therapy plan available','No prescribed activities have been recorded for this pet yet.')
    def render_appointments(self, p, tasks, done, percent):
        label(self.body,date.today().strftime('%B %d, %Y'),16,True)
        for a in sorted(p['appointments'],key=lambda x:x['when']): self.card(a['name'],a['when'].replace('T',' ')+'\n'+a['clinic'],SAND)
        if not p['appointments']: self.card('No appointments yet')
        label(self.body,'View recorded appointments. Contact your clinic to book or reschedule.')
    def add_note(self, p):
        def update(v): p['notes'].append({'date':str(date.today()),'author':self.data['owner'],'text':required(v['Care note'])}); self.save()
        self.form('Add personal care note',[('Care note','')],update)
    def notes(self): p=self.pet(); messagebox.showinfo('Personal care notes','\n\n'.join(n['date']+' • '+n['author']+'\n'+n['text'] for n in p['notes']) if p and p['notes'] else 'No personal notes yet. Add one from Home.')
    def alerts(self):
        p=self.pet(); lines=[]
        lines=[a['when'].replace('T',' ')+' • '+a['name'] for a in p['appointments'] if a['when']>=datetime.now().isoformat(timespec='minutes')] if p else []
        if p and any(not t['done'] for t in p['tasks']): lines.append('Therapy activities pending.')
        messagebox.showinfo('Reminders','\n'.join(lines) or 'No pending reminders.')
    def render_progress(self, p, tasks, done, percent):
        bar(self.card(f'Therapy completion: {percent}%',f'{done} of {len(tasks)} activities. Not a clinical recovery score.',MINT),percent); label(self.body,'Wellness history',16,True)
        if not p['logs']: self.card('No wellness records yet','Existing wellness records will appear here when available.')
        for day,v in sorted(p['logs'].items(),reverse=True): f=self.card(day,v['Mood']+' · '+v['Mobility']+'\n'+v['Notes']); label(f,'Energy: '+v['Energy']+'/10'); bar(f,int(v['Energy'])*10); label(f,'Appetite: '+v['Appetite']+'/10'); bar(f,int(v['Appetite'])*10)
        button(self.body,'View care notes',self.notes,MINT)
    def render_payments(self):
        if not self.data['pets']: self.card('No pet registered','Add a pet first to view payment information.',MINT); button(self.body,'+ Add pet',self.edit_pet); return
        try: email=self.data['email']; demo_bill(email); records=bills(email)
        except sqlite3.Error as e: self.card('Unable to load payments',str(e),SAND); return
        due=sum(b['amount_cents'] for b in records if b['status']!='Paid'); label(self.card('Total amount to pay','Includes unpaid and pending bills.',NAVY),money(due),26,True,WHITE); label(self.body,'Payment options',16,True); button(self.body,'Pay Now',lambda:self.pay([b for b in records if b['status']!='Paid']))
        if not records: self.card('No bills yet','Your charges will appear here once recorded by the clinic.',MINT)
        for b in records:
            f=self.card(b['description'],f"Bill #{b['id']} · {b['status']} · {b['method'] or 'No method'}\n{b['reference']}",MINT if b['status']=='Paid' else WHITE); label(f,money(b['amount_cents']),19,True)
            if b['status']!='Paid': button(f,'Change payment option' if b['status']=='Pending' else 'Pay Now',lambda b=b:self.pay([b]))
    def pay(self,records):
        w=tk.Toplevel(self.root); w.title('Choose payment method'); w.transient(self.root); w.grab_set(); f=tk.Frame(w,bg=BG,padx=20,pady=15); f.pack(fill='both',expand=True); label(f,'Choose payment method',20,True); options={f"#{b['id']} {b['description']} — {money(b['amount_cents'])}":b for b in records}; selected=tk.StringVar(w,value=next(iter(options),'No outstanding bills')); ttk.Combobox(f,textvariable=selected,values=list(options) or ['No outstanding bills'],state='readonly',width=48).pack(fill='x')
        def method(m):
            b=options.get(selected.get()); details=json.loads(b['payment_details'] or '{}') if b and b['method']==m else {}; details['reference']=b['reference'] if b and b['method']==m else ''
            def submit(v): choose_payment(self.data['email'],b['id'],m,v); self.root.after_idle(lambda: (w.destroy(), self.show('Payments'), messagebox.showinfo('Payment saved','Awaiting clinic confirmation.')))
            self.form(m+' payment information — '+money(b['amount_cents'] if b else 0),[(title,details.get(key,'')) for key,title in METHODS[m].fields],submit,w,bool(b))
        for m in METHODS: button(f,m,lambda m=m:method(m))
        label(f,'Pay externally using clinic instructions. Enter receipt information only.' if records else 'Preview only. No payment is required. Do not enter real information.'); button(f,'Cancel',w.destroy,MINT)
    def billing(self):
        self.body=tk.Frame(self.root,bg=BG,padx=20,pady=15); self.body.pack(fill='both',expand=True); label(self.body,'PAWgress • Local billing',20,True); label(self.body,'Trusted local operator only. Verify receipt independently.'); tree=ttk.Treeview(self.body,columns=('Email','Service','Amount','Method','Status'),show='headings'); tree.pack(fill='both',expand=True)
        for c in tree['columns']: tree.heading(c,text=c); tree.column(c,width=150)
        def refresh():
            tree.delete(*tree.get_children())
            for b in bills(): tree.insert('','end',iid=str(b['id']),values=(b['email'],b['description'],money(b['amount_cents']),b['method'],b['status']))
        def create(v):
            try: amount=Decimal(v['Amount (PHP)'])*100
            except InvalidOperation: raise ValueError('Enter a valid peso amount.')
            if not amount.is_finite() or amount!=amount.to_integral_value() or not 0<amount<=999999999: raise ValueError('Enter a positive amount with at most two decimal places.')
            with connect() as db: db.execute('INSERT INTO payments(email,description,pet_name,amount_cents) VALUES (?,?,?,?)',(v['Customer email'].lower(),required(v['Service']),v['Pet name'],int(amount)))
            refresh()
        def selected(): ensure(tree.selection(),'Select a bill first.'); return int(tree.selection()[0])
        def verify():
            try:
                i=selected()
                if not messagebox.askyesno('Verify','Have you confirmed receipt of the full amount?'): return
                with connect() as db:
                    if db.execute("UPDATE payments SET status='Paid',paid_at=CURRENT_TIMESTAMP WHERE id=? AND status='Pending'",(i,)).rowcount!=1: raise ValueError('Only pending payments can be verified.')
                refresh()
            except (ValueError,sqlite3.Error) as e: messagebox.showerror('Cannot verify',str(e))
        def details():
            try: b=next(b for b in bills() if b['id']==selected()); messagebox.showinfo('Payment information',f"{b['method']}\n{b['payment_details']}\nReference: {b['reference']}")
            except (ValueError,StopIteration,sqlite3.Error) as e: messagebox.showwarning('Select bill',str(e) or 'Bill unavailable.')
        button(self.body,'Create bill',lambda:self.form('Create bill',[('Customer email',('',list(load()))),('Pet name',''),('Service',''),('Amount (PHP)','')],create)); button(self.body,'View payment information',details,MINT); button(self.body,'Confirm received payment',verify); button(self.body,'Refresh bills',refresh,MINT); refresh()
if __name__=='__main__':
    try: App('--billing' in sys.argv).root.mainloop()
    except (sqlite3.Error,OSError) as e: messagebox.showerror('PAWgress startup failed',str(e))
