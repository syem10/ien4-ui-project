"""Tkinter user interface. Views call the database/logic layers."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
import csv
from pathlib import Path
from .database import Database
from .logic import CATEGORIES, CURRENCIES, validate_transaction, money

BG='#F4F6FA'; NAV='#17243A'; ACCENT='#2563EB'; TEXT='#182230'; MUTED='#687386'; WHITE='#FFFFFF'

class TrackerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.db=Database()
        self.currency=self.db.get_setting('currency','EUR')
        self.title('Personal Expense & Income Tracker')
        self.geometry('1180x760'); self.minsize(850,580); self.configure(bg=BG)
        self._style(); self._menu(); self._shell(); self.show_page('Dashboard')
        self.bind('<Control-n>',lambda e:self.open_transaction_dialog())
        self.bind('<Control-f>',lambda e:self.focus_search())
        self.bind('<Control-e>',lambda e:self.export_csv())
        self.bind('<F5>',lambda e:self.refresh())

    def _style(self):
        s=ttk.Style(self); s.theme_use('clam')
        s.configure('TFrame',background=BG); s.configure('TLabel',background=BG,foreground=TEXT,font=('Segoe UI',10))
        s.configure('Title.TLabel',font=('Segoe UI',22,'bold'),foreground=TEXT)
        s.configure('Muted.TLabel',foreground=MUTED)
        s.configure('TButton',font=('Segoe UI',10),padding=(12,8))
        s.configure('Accent.TButton',background=ACCENT,foreground='white')
        s.map('Accent.TButton',background=[('active','#1D4ED8')])
        s.configure('Treeview',font=('Segoe UI',10),rowheight=30,background='white',fieldbackground='white')
        s.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),padding=8)
        s.configure('TLabelframe',background=BG); s.configure('TLabelframe.Label',background=BG,font=('Segoe UI',10,'bold'))

    def _menu(self):
        bar=tk.Menu(self); filem=tk.Menu(bar,tearoff=False)
        filem.add_command(label='New transaction',accelerator='Ctrl+N',command=self.open_transaction_dialog)
        filem.add_command(label='Export transactions to CSV',accelerator='Ctrl+E',command=self.export_csv)
        filem.add_separator(); filem.add_command(label='Exit',command=self.destroy)
        view=tk.Menu(bar,tearoff=False)
        for page in ['Dashboard','Transactions','Reports','Settings']: view.add_command(label=page,command=lambda p=page:self.show_page(p))
        helpm=tk.Menu(bar,tearoff=False); helpm.add_command(label='About',command=lambda:messagebox.showinfo('About','Personal Expense & Income Tracker\nPython + Tkinter + SQLite'))
        bar.add_cascade(label='File',menu=filem); bar.add_cascade(label='View',menu=view); bar.add_cascade(label='Help',menu=helpm); self.config(menu=bar)

    def _shell(self):
        shell=tk.Frame(self,bg=BG); shell.pack(fill='both',expand=True)
        side=tk.Frame(shell,bg=NAV,width=205); side.pack(side='left',fill='y'); side.pack_propagate(False)
        tk.Label(side,text='MY FINANCES',bg=NAV,fg='white',font=('Segoe UI',16,'bold')).pack(anchor='w',padx=20,pady=(26,4))
        tk.Label(side,text='Personal tracker',bg=NAV,fg='#B9C6D8',font=('Segoe UI',9)).pack(anchor='w',padx=20,pady=(0,30))
        self.nav_buttons={}
        for name,ico in [('Dashboard','▦'),('Transactions','⇄'),('Reports','▤'),('Settings','⚙')]:
            b=tk.Button(side,text=f'  {ico}   {name}',anchor='w',bd=0,relief='flat',bg=NAV,fg='#E6EDF7',activebackground='#2C3C56',activeforeground='white',font=('Segoe UI',11),padx=18,pady=13,command=lambda n=name:self.show_page(n))
            b.pack(fill='x',padx=9,pady=3); self.nav_buttons[name]=b
        tk.Label(side,text='Ctrl+N  New transaction\nCtrl+F  Search\nF5  Refresh',justify='left',bg=NAV,fg='#AAB8CC',font=('Segoe UI',9)).pack(side='bottom',anchor='w',padx=20,pady=22)
        self.content=tk.Frame(shell,bg=BG); self.content.pack(side='left',fill='both',expand=True)
        self.status=tk.StringVar(value='Ready')
        tk.Label(self,bg='#E8EDF5',fg=MUTED,textvariable=self.status,anchor='w',padx=12,pady=5,font=('Segoe UI',9)).pack(side='bottom',fill='x')

    def show_page(self,name):
        self.current_page=name
        for n,b in self.nav_buttons.items(): b.configure(bg='#2C3C56' if n==name else NAV)
        for w in self.content.winfo_children(): w.destroy()
        if name=='Dashboard': self.build_dashboard()
        elif name=='Transactions': self.build_transactions()
        elif name=='Reports': self.build_reports()
        elif name=='Settings': self.build_settings()
        self.status.set(f'{name} opened')

    def header(self,title,subtitle):
        top=ttk.Frame(self.content); top.pack(fill='x',padx=28,pady=(24,16))
        ttk.Label(top,text=title,style='Title.TLabel').pack(anchor='w')
        ttk.Label(top,text=subtitle,style='Muted.TLabel').pack(anchor='w',pady=(4,0))

    def card(self,parent,title,value,accent):
        f=tk.Frame(parent,bg=WHITE,highlightbackground='#E4E9F1',highlightthickness=1)
        tk.Frame(f,bg=accent,height=4).pack(fill='x')
        tk.Label(f,text=title,bg=WHITE,fg=MUTED,font=('Segoe UI',10)).pack(anchor='w',padx=17,pady=(13,4))
        v=tk.Label(f,text=value,bg=WHITE,fg=TEXT,font=('Segoe UI',19,'bold')); v.pack(anchor='w',padx=17,pady=(0,15))
        return f,v

    def build_dashboard(self):
        self.header('Dashboard','Your financial overview at a glance')
        income,expense,balance=self.db.totals()
        cards=ttk.Frame(self.content); cards.pack(fill='x',padx=28)
        for i,(label,val,col) in enumerate([('TOTAL INCOME',money(income,self.currency),'#16A36A'),('TOTAL EXPENSES',money(expense,self.currency),'#E45B63'),('CURRENT BALANCE',money(balance,self.currency),ACCENT)]):
            f,_=self.card(cards,label,val,col); f.grid(row=0,column=i,sticky='nsew',padx=(0,12 if i<2 else 0))
            cards.columnconfigure(i,weight=1)
        row=ttk.Frame(self.content); row.pack(fill='both',expand=True,padx=28,pady=22)
        left=ttk.LabelFrame(row,text='Recent transactions',padding=12); left.pack(side='left',fill='both',expand=True)
        self.tree=ttk.Treeview(left,columns=('date','kind','category','amount'),show='headings',height=10)
        for c,t,w in [('date','Date',105),('kind','Type',100),('category','Category',150),('amount','Amount',120)]: self.tree.heading(c,text=t); self.tree.column(c,width=w,anchor='w')
        self.tree.pack(fill='both',expand=True)
        for r in self.db.list_transactions()[:8]: self.tree.insert('', 'end',values=(r['tx_date'],r['kind'],r['category'],money(r['amount'],self.currency)))
        right=ttk.Frame(row); right.pack(side='left',fill='y',padx=(16,0))
        ttk.Label(right,text='Quick actions',font=('Segoe UI',12,'bold')).pack(anchor='w',pady=(0,10))
        ttk.Button(right,text='+ Add transaction',style='Accent.TButton',command=self.open_transaction_dialog).pack(fill='x',pady=4)
        ttk.Button(right,text='View all transactions',command=lambda:self.show_page('Transactions')).pack(fill='x',pady=4)
        ttk.Button(right,text='Open reports',command=lambda:self.show_page('Reports')).pack(fill='x',pady=4)

    def build_transactions(self):
        self.header('Transactions','Add, review, search, edit and delete your records')
        toolbar=ttk.Frame(self.content); toolbar.pack(fill='x',padx=28,pady=(0,12))
        self.search_var=tk.StringVar(); self.search_entry=ttk.Entry(toolbar,textvariable=self.search_var,width=26); self.search_entry.pack(side='left',padx=(0,8)); self.search_entry.insert(0,'')
        self.search_entry.bind('<KeyRelease>',lambda e:self.refresh_transactions())
        self.kind_var=tk.StringVar(value='All'); kind=ttk.Combobox(toolbar,textvariable=self.kind_var,values=['All','Income','Expense'],state='readonly',width=11); kind.pack(side='left',padx=5); kind.bind('<<ComboboxSelected>>',lambda e:self.refresh_transactions())
        self.category_var=tk.StringVar(value='All'); cat=ttk.Combobox(toolbar,textvariable=self.category_var,values=['All']+CATEGORIES,state='readonly',width=17); cat.pack(side='left',padx=5); cat.bind('<<ComboboxSelected>>',lambda e:self.refresh_transactions())
        ttk.Button(toolbar,text='Clear filters',command=self.clear_filters).pack(side='left',padx=5)
        ttk.Button(toolbar,text='+ Add transaction',style='Accent.TButton',command=self.open_transaction_dialog).pack(side='right')
        area=ttk.Frame(self.content); area.pack(fill='both',expand=True,padx=28,pady=(0,20))
        cols=('id','date','kind','category','description','amount')
        self.tx_tree=ttk.Treeview(area,columns=cols,show='headings',selectmode='browse')
        for c,t,w in [('id','ID',55),('date','Date',105),('kind','Type',90),('category','Category',140),('description','Description',260),('amount','Amount',120)]: self.tx_tree.heading(c,text=t); self.tx_tree.column(c,width=w,anchor='w')
        sy=ttk.Scrollbar(area,orient='vertical',command=self.tx_tree.yview); sx=ttk.Scrollbar(area,orient='horizontal',command=self.tx_tree.xview); self.tx_tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        self.tx_tree.grid(row=0,column=0,sticky='nsew'); sy.grid(row=0,column=1,sticky='ns'); sx.grid(row=1,column=0,sticky='ew'); area.rowconfigure(0,weight=1); area.columnconfigure(0,weight=1)
        actions=ttk.Frame(self.content); actions.pack(fill='x',padx=28,pady=(0,18))
        ttk.Button(actions,text='Edit selected',command=self.edit_selected).pack(side='left',padx=(0,8)); ttk.Button(actions,text='Delete selected',command=self.delete_selected).pack(side='left',padx=8); ttk.Button(actions,text='Export CSV',command=self.export_csv).pack(side='right')
        self.refresh_transactions()

    def refresh_transactions(self):
        if not hasattr(self,'tx_tree') or not self.tx_tree.winfo_exists(): return
        for i in self.tx_tree.get_children(): self.tx_tree.delete(i)
        rows=self.db.list_transactions(self.search_var.get(),self.kind_var.get(),self.category_var.get())
        for r in rows: self.tx_tree.insert('','end',iid=str(r['id']),values=(r['id'],r['tx_date'],r['kind'],r['category'],r['description'],money(r['amount'],self.currency)))
        self.status.set(f'{len(rows)} transaction(s) found')

    def clear_filters(self):
        self.search_var.set(''); self.kind_var.set('All'); self.category_var.set('All'); self.refresh_transactions()

    def selected_id(self):
        tree=getattr(self,'tx_tree',None)
        if tree and tree.winfo_exists() and tree.selection(): return int(tree.selection()[0])
        messagebox.showwarning('Select a transaction','Please select a transaction first.'); return None

    def edit_selected(self):
        tx_id=self.selected_id()
        if tx_id: self.open_transaction_dialog(self.db.get_transaction(tx_id))

    def delete_selected(self):
        tx_id=self.selected_id()
        if tx_id and messagebox.askyesno('Confirm delete','Delete the selected transaction? This cannot be undone.'):
            self.db.delete_transaction(tx_id); self.refresh_transactions(); self.status.set('Transaction deleted')

    def open_transaction_dialog(self,row=None):
        win=tk.Toplevel(self); win.title('Edit transaction' if row else 'Add transaction'); win.transient(self); win.grab_set(); win.resizable(False,False)
        frame=ttk.Frame(win,padding=22); frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='Edit transaction' if row else 'New transaction',font=('Segoe UI',16,'bold')).grid(row=0,column=0,columnspan=2,sticky='w',pady=(0,14))
        kind=tk.StringVar(value=row['kind'] if row else 'Expense'); amount=tk.StringVar(value=str(row['amount']) if row else ''); category=tk.StringVar(value=row['category'] if row else 'Fuel'); txdate=tk.StringVar(value=row['tx_date'] if row else date.today().isoformat()); desc=tk.StringVar(value=row['description'] if row else ''); include=tk.BooleanVar(value=bool(row['include_report']) if row else True)
        errors={}
        def field(r,label,var,widget='entry',values=None):
            ttk.Label(frame,text=label).grid(row=r,column=0,sticky='w',pady=6)
            if widget=='combo': w=ttk.Combobox(frame,textvariable=var,values=values,state='readonly',width=28)
            else: w=ttk.Entry(frame,textvariable=var,width=31)
            w.grid(row=r,column=1,sticky='ew',pady=6)
            errors[label]=ttk.Label(frame,text='',foreground='#C62828',font=('Segoe UI',8)); errors[label].grid(row=r+1,column=1,sticky='w')
            return w
        ttk.Label(frame,text='Type').grid(row=1,column=0,sticky='w',pady=6)
        types=ttk.Frame(frame); types.grid(row=1,column=1,sticky='w')
        ttk.Radiobutton(types,text='Income',variable=kind,value='Income').pack(side='left'); ttk.Radiobutton(types,text='Expense',variable=kind,value='Expense').pack(side='left',padx=12)
        field(2,'Amount',amount); field(4,'Category',category,'combo',CATEGORIES); field(6,'Date (YYYY-MM-DD)',txdate); field(8,'Description',desc)
        ttk.Checkbutton(frame,text='Include this transaction in reports',variable=include).grid(row=10,column=1,sticky='w',pady=8)
        def save():
            errs,val=validate_transaction(kind.get(),amount.get(),category.get(),txdate.get())
            for k,label in [('amount','Amount'),('category','Category'),('date','Date (YYYY-MM-DD)')]: errors[label].configure(text=errs.get(k,''))
            if errs: return
            data={'kind':kind.get(),'amount':val,'category':category.get(),'tx_date':txdate.get(),'description':desc.get().strip(),'include_report':int(include.get())}
            if row: self.db.update_transaction(row['id'],data)
            else: self.db.add_transaction(data)
            win.destroy(); self.refresh()
            if self.current_page!='Transactions': self.show_page('Transactions')
            self.status.set('Transaction saved successfully')
        buttons=ttk.Frame(frame); buttons.grid(row=11,column=0,columnspan=2,sticky='e',pady=(12,0))
        ttk.Button(buttons,text='Cancel',command=win.destroy).pack(side='right',padx=(8,0)); ttk.Button(buttons,text='Save transaction',style='Accent.TButton',command=save).pack(side='right')
        win.bind('<Control-s>',lambda _event:save())
        frame.columnconfigure(1,weight=1)

    def build_reports(self):
        self.header('Reports','Understand your income and spending by month')
        bar=ttk.Frame(self.content); bar.pack(fill='x',padx=28,pady=(0,14))
        months=self.db.months(); current=date.today().strftime('%Y-%m'); opts=sorted(set(months+[current]),reverse=True)
        self.report_month=tk.StringVar(value=current)
        ttk.Label(bar,text='Month (YYYY-MM):').pack(side='left'); combo=ttk.Combobox(bar,textvariable=self.report_month,values=opts,state='readonly',width=12); combo.pack(side='left',padx=8); combo.bind('<<ComboboxSelected>>',lambda e:self.refresh_reports())
        self.report_cards=ttk.Frame(self.content); self.report_cards.pack(fill='x',padx=28)
        self.report_body=ttk.Frame(self.content); self.report_body.pack(fill='both',expand=True,padx=28,pady=20)
        self.refresh_reports()

    def refresh_reports(self):
        if not hasattr(self,'report_cards') or not self.report_cards.winfo_exists(): return
        for w in self.report_cards.winfo_children(): w.destroy()
        inc,exp,bal=self.db.totals(self.report_month.get())
        for i,(label,val,col) in enumerate([('MONTHLY INCOME',inc,'#16A36A'),('MONTHLY EXPENSES',exp,'#E45B63'),('MONTHLY BALANCE',bal,ACCENT)]):
            f,_=self.card(self.report_cards,label,money(val,self.currency),col); f.grid(row=0,column=i,sticky='nsew',padx=(0,12 if i<2 else 0)); self.report_cards.columnconfigure(i,weight=1)
        for w in self.report_body.winfo_children(): w.destroy()
        box=ttk.LabelFrame(self.report_body,text='Expense breakdown by category',padding=14); box.pack(fill='both',expand=True)
        rows=self.db.category_totals(self.report_month.get())
        if not rows: ttk.Label(box,text='No expense records for this month yet.',style='Muted.TLabel').pack(anchor='w',pady=12); return
        maxv=max(float(r['total']) for r in rows) or 1
        for r in rows:
            line=ttk.Frame(box); line.pack(fill='x',pady=7)
            ttk.Label(line,text=r['category'],width=20).pack(side='left')
            canvas=tk.Canvas(line,height=18,bg='#E9EEF6',highlightthickness=0); canvas.pack(side='left',fill='x',expand=True,padx=10)
            canvas.update_idletasks(); width=max(4,int(canvas.winfo_width()*float(r['total'])/maxv)); canvas.create_rectangle(0,2,width,16,fill=ACCENT,outline='')
            ttk.Label(line,text=money(float(r['total']),self.currency),width=13,anchor='e').pack(side='right')

    def build_settings(self):
        self.header('Settings','Configure how the tracker displays your money')
        panel=ttk.LabelFrame(self.content,text='Preferences',padding=20); panel.pack(anchor='nw',padx=28,pady=8,fill='x')
        ttk.Label(panel,text='Display currency').grid(row=0,column=0,sticky='w',pady=8)
        cur=tk.StringVar(value=self.currency); combo=ttk.Combobox(panel,textvariable=cur,values=list(CURRENCIES.keys()),state='readonly',width=15); combo.grid(row=0,column=1,sticky='w',padx=14)
        ttk.Label(panel,text='Currency changes display only; existing amounts are not converted.',style='Muted.TLabel').grid(row=1,column=0,columnspan=2,sticky='w',pady=(0,12))
        def save():
            self.currency=cur.get(); self.db.set_setting('currency',self.currency); self.refresh(); messagebox.showinfo('Settings saved','Currency preference saved.')
        ttk.Button(panel,text='Save settings',style='Accent.TButton',command=save).grid(row=2,column=1,sticky='w',padx=14)
        helpbox=ttk.LabelFrame(self.content,text='About this application',padding=18); helpbox.pack(fill='x',padx=28,pady=18)
        ttk.Label(helpbox,text='Personal Expense & Income Tracker\nBuilt with Python, Tkinter and SQLite.\nYour database is stored locally in the data/ folder.',justify='left').pack(anchor='w')

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV files','*.csv')],initialfile='transactions.csv')
        if not path: return
        rows=self.db.list_transactions()
        with open(path,'w',newline='',encoding='utf-8-sig') as f:
            writer=csv.writer(f); writer.writerow(['ID','Type','Amount','Category','Date','Description','Include in reports'])
            for r in rows: writer.writerow([r['id'],r['kind'],r['amount'],r['category'],r['tx_date'],r['description'],r['include_report']])
        messagebox.showinfo('Export complete',f'Exported {len(rows)} transaction(s).')

    def focus_search(self):
        self.show_page('Transactions'); self.search_entry.focus_set()

    def refresh(self): self.show_page(self.current_page)
