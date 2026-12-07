import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date

from config import APP_NAME, THEME, BLOOD_GROUPS
from database import init_db, get_connection
from auth import register_donor, login_donor, login_admin


class BloodBridge(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry('1180x740')
        self.minsize(900, 620)
        self.configure(bg=THEME['bg'])
        self.user = None
        self.role = None
        self.page = None
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('Treeview', rowheight=27, font=('Segoe UI', 9))
        style.configure('Treeview.Heading', font=('Segoe UI', 9, 'bold'), background='#FEE2E2')
        self.welcome()

    def clear(self):
        if self.page is not None:
            self.page.destroy()
        self.page = tk.Frame(self, bg=THEME['bg'])
        self.page.pack(fill='both', expand=True)

    def lbl(self, parent, text, size=10, bold=False, bg=None, fg=None):
        return tk.Label(parent, text=text, font=('Segoe UI', size, 'bold' if bold else 'normal'),
                        bg=bg or THEME['bg'], fg=fg or THEME['text'])

    def btn(self, parent, text, command, color=None):
        return tk.Button(parent, text=text, command=command, bg=color or THEME['red'], fg='white',
                         activebackground=THEME['dark'], activeforeground='white', relief='flat',
                         padx=12, pady=8, font=('Segoe UI', 9, 'bold'), cursor='hand2')

    def entry(self, parent, show=None, width=32):
        return tk.Entry(parent, font=('Segoe UI', 10), relief='solid', bd=1, show=show or '', width=width)

    def welcome(self):
        self.clear()
        frame = self.page
        tk.Frame(frame, bg=THEME['red'], height=12).pack(fill='x')
        box = tk.Frame(frame, bg=THEME['bg'])
        box.place(relx=.5, rely=.48, anchor='center')
        self.lbl(box, '♥ BLOODBRIDGE', 30, True, fg=THEME['dark']).pack(pady=5)
        self.lbl(box, 'BloodBridge - Blood Donation Management System', 14, fg=THEME['muted']).pack(pady=(0, 20))
        card = tk.Frame(box, bg='white', padx=42, pady=28, highlightthickness=1,
                        highlightbackground=THEME['border'])
        card.pack()
        self.btn(card, 'Request Blood (No Login Required)', self.public_request).pack(fill='x', pady=6)
        self.btn(card, 'Track Blood Request', self.track_request, THEME['green']).pack(fill='x', pady=6)
        self.btn(card, 'Donor Login', self.donor_login, THEME['dark']).pack(fill='x', pady=6)
        self.btn(card, 'New Donor Registration', self.registration, THEME['green']).pack(fill='x', pady=6)
        self.btn(card, 'Admin Login', self.admin_login, '#374151').pack(fill='x', pady=6)
        self.lbl(box, 'Built with Python • Tkinter • SQLite', 9, fg=THEME['muted']).pack(pady=15)

    def form(self, title, fields, callback):
        """Scrollable form so its submit button remains reachable on smaller displays."""
        self.clear()
        frame = self.page
        self.btn(frame, '← Back', self.welcome, '#374151').pack(anchor='w', padx=22, pady=12)
        outer = tk.Frame(frame, bg=THEME['bg'])
        outer.pack(fill='both', expand=True, padx=20, pady=(0, 15))
        canvas = tk.Canvas(outer, bg=THEME['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        card = tk.Frame(canvas, bg='white', padx=30, pady=24,
                        highlightthickness=1, highlightbackground=THEME['border'])
        window = canvas.create_window((0, 0), window=card, anchor='n')
        card.bind('<Configure>', lambda _e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>', lambda e: canvas.itemconfigure(window, width=max(420, e.width - 20)))
        self.lbl(card, title, 20, True, 'white', THEME['dark']).pack(anchor='w', pady=(0, 12))
        widgets = {}
        for key, caption, kind in fields:
            self.lbl(card, caption, 9, True, 'white').pack(anchor='w', pady=(7, 2))
            if kind == 'blood':
                widget = ttk.Combobox(card, values=BLOOD_GROUPS, state='readonly', width=34)
                widget.current(0)
            elif kind == 'gender':
                widget = ttk.Combobox(card, values=['Female', 'Male', 'Other', 'Prefer not to say'],
                                      state='readonly', width=34)
                widget.current(0)
            elif kind == 'urgency':
                widget = ttk.Combobox(card, values=['Normal', 'Urgent'], state='readonly', width=34)
                widget.current(0)
            else:
                widget = self.entry(card, '*' if kind == 'password' else None, width=38)
            widget.pack(anchor='w', ipady=4)
            widgets[key] = widget
        self.btn(card, 'Submit', lambda: callback(widgets)).pack(fill='x', pady=(20, 0))
        # Mouse-wheel scrolling on Windows and Linux.
        canvas.bind_all('<MouseWheel>', lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), 'units'))
        canvas.bind_all('<Button-4>', lambda _e: canvas.yview_scroll(-1, 'units'))
        canvas.bind_all('<Button-5>', lambda _e: canvas.yview_scroll(1, 'units'))
        return widgets

    @staticmethod
    def values(widgets):
        return {key: widget.get().strip() for key, widget in widgets.items()}

    def registration(self):
        fields = [('name', 'Full name', 'text'), ('age', 'Age', 'text'),
                  ('gender', 'Gender', 'gender'), ('phone', 'Phone number', 'text'),
                  ('email', 'Email', 'text'), ('blood', 'Blood group', 'blood'),
                  ('city', 'City', 'text'), ('address', 'Address', 'text'),
                  ('password', 'Password (minimum 6 characters)', 'password'),
                  ('share', 'Allow contact sharing? (yes/no)', 'text')]
        self.form('Donor Registration', fields, self.save_registration)

    def save_registration(self, widgets):
        values = self.values(widgets)
        try:
            if not all(values.values()):
                raise ValueError('Please complete every field.')
            age = int(values['age'])
            if age < 18 or age > 65:
                raise ValueError('For this demo, donor registration age must be 18–65. Follow local blood-bank eligibility rules.')
            if len(values['password']) < 6:
                raise ValueError('Password must contain at least 6 characters.')
            if '@' not in values['email']:
                raise ValueError('Enter a valid email address.')
            if values['share'].lower() not in ('yes', 'no'):
                raise ValueError('Contact sharing must be yes or no.')
            register_donor((values['name'], age, values['gender'], values['phone'], values['email'],
                            values['blood'], values['city'], values['address'], values['password'],
                            1 if values['share'].lower() == 'yes' else 0))
            messagebox.showinfo('Success', 'Donor account created. You can now log in.')
            self.donor_login()
        except ValueError as exc:
            messagebox.showerror('Invalid details', str(exc))
        except Exception as exc:
            messagebox.showerror('Registration failed', f'Could not register: {exc}')

    def donor_login(self):
        self.form('Donor Login', [('email', 'Email', 'text'), ('password', 'Password', 'password')], self.do_donor_login)

    def admin_login(self):
        self.form('Admin Login', [('email', 'Admin email', 'text'), ('password', 'Password', 'password')], self.do_admin_login)

    def do_donor_login(self, widgets):
        values = self.values(widgets)
        self.user = login_donor(values['email'], values['password'])
        if not self.user:
            messagebox.showerror('Login failed', 'Invalid donor credentials.')
            return
        self.role = 'donor'
        self.donor_dashboard()

    def do_admin_login(self, widgets):
        values = self.values(widgets)
        self.user = login_admin(values['email'], values['password'])
        if not self.user:
            messagebox.showerror('Login failed', 'Invalid admin credentials.')
            return
        self.role = 'admin'
        self.admin_dashboard()

    def public_request(self):
        fields = [
            ('requester', 'Requester name (person submitting form)', 'text'),
            ('patient', 'Patient name', 'text'),
            ('contact', 'Requester contact number', 'text'),
            ('blood', 'Required blood group', 'blood'),
            ('hospital', 'Hospital name', 'text'),
            ('city', 'City', 'text'),
            ('units', 'Units required', 'text'),
            ('urgency', 'Urgency', 'urgency')
        ]
        self.form('Public Blood Request (No Login Required)', fields, self.save_public_request)

    def save_public_request(self, widgets):
        values = self.values(widgets)
        try:
            if not all(values.values()):
                raise ValueError('Please complete every field.')
            units = int(values['units'])
            if units < 1 or units > 20:
                raise ValueError('Units must be between 1 and 20 for this demo.')
            if len(''.join(ch for ch in values['contact'] if ch.isdigit())) < 7:
                raise ValueError('Enter a valid contact number.')
            with get_connection() as con:
                cur = con.execute('''INSERT INTO BloodRequests
                    (patient_name, blood_group, hospital, city, contact, units, request_date,
                     requester_name, urgency, donor_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)''',
                    (values['patient'], values['blood'], values['hospital'], values['city'],
                     values['contact'], units, str(date.today()), values['requester'], values['urgency']))
                request_id = cur.lastrowid
            messagebox.showinfo('Request submitted',
                                f'Your request has been saved for admin review.\n\nRequest ID: BB{request_id:05d}\n'
                                'Keep this ID and your contact number to track the status.')
            self.welcome()
        except ValueError as exc:
            messagebox.showerror('Invalid request', str(exc))
        except Exception as exc:
            messagebox.showerror('Request failed', str(exc))

    def track_request(self):
        fields = [('request_id', 'Request ID (example: BB00001 or 1)', 'text'),
                  ('contact', 'Contact number used in request', 'text')]
        self.form('Track Blood Request', fields, self.lookup_request)

    def lookup_request(self, widgets):
        values = self.values(widgets)
        try:
            if not all(values.values()):
                raise ValueError('Enter both Request ID and contact number.')
            raw_id = values['request_id'].strip().upper().replace('BB', '')
            request_id = int(raw_id)
            with get_connection() as con:
                row = con.execute('''SELECT request_id, patient_name, blood_group, hospital, city,
                    units, request_date, status, urgency FROM BloodRequests
                    WHERE request_id=? AND contact=?''', (request_id, values['contact'])).fetchone()
            if not row:
                messagebox.showwarning('Not found', 'No request matched that ID and contact number.')
                return
            labels = ('Request ID', 'Patient', 'Blood Group', 'Hospital', 'City', 'Units', 'Date', 'Status', 'Urgency')
            details = '\n'.join(f'{label}: {value}' for label, value in zip(labels, row))
            messagebox.showinfo('Request Status', details)
        except ValueError:
            messagebox.showerror('Invalid details', 'Request ID must be like BB00001 or 1.')
        except Exception as exc:
            messagebox.showerror('Tracking error', str(exc))

    def shell(self, title, navigation):
        self.clear()
        root = self.page
        sidebar = tk.Frame(root, bg=THEME['dark'], width=225)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)
        self.lbl(sidebar, '♥ BLOODBRIDGE', 17, True, THEME['dark'], 'white').pack(anchor='w', padx=16, pady=(24, 3))
        self.lbl(sidebar, 'Management Console', 9, bg=THEME['dark'], fg='#FECACA').pack(anchor='w', padx=16, pady=(0, 20))
        for name, callback in navigation:
            tk.Button(sidebar, text=name, command=callback, anchor='w', bg=THEME['dark'], fg='white',
                     activebackground=THEME['red'], relief='flat', padx=17, pady=10,
                     font=('Segoe UI', 9), cursor='hand2').pack(fill='x')
        self.btn(sidebar, 'Logout', self.logout).pack(side='bottom', fill='x', padx=16, pady=20)
        area = tk.Frame(root, bg=THEME['bg'], padx=25, pady=22)
        area.pack(side='left', fill='both', expand=True)
        top = tk.Frame(area, bg=THEME['bg'])
        top.pack(fill='x')
        self.lbl(top, title, 20, True, fg=THEME['dark']).pack(side='left')
        self.lbl(top, 'Welcome, ' + self.user[1], 9, fg=THEME['muted']).pack(side='right')
        self.content = tk.Frame(area, bg=THEME['bg'])
        self.content.pack(fill='both', expand=True, pady=(20, 0))
        return self.content

    def logout(self):
        self.user = None
        self.role = None
        self.welcome()

    def heading(self, parent, title, subtitle=''):
        self.lbl(parent, title, 17, True, fg=THEME['dark']).pack(anchor='w')
        self.lbl(parent, subtitle, 9, fg=THEME['muted']).pack(anchor='w', pady=(2, 12))

    def stats(self, parent, items):
        row = tk.Frame(parent, bg=THEME['bg'])
        row.pack(fill='x', pady=10)
        for title, number in items:
            box = tk.Frame(row, bg='white', padx=18, pady=18,
                           highlightbackground=THEME['border'], highlightthickness=1)
            box.pack(side='left', fill='both', expand=True, padx=(0, 10))
            self.lbl(box, str(number), 23, True, 'white', THEME['red']).pack(anchor='w')
            self.lbl(box, title, 9, bg='white', fg=THEME['muted']).pack(anchor='w')

    def count(self, table, where='1=1', args=()):
        with get_connection() as con:
            return con.execute(f'SELECT COUNT(*) FROM {table} WHERE {where}', args).fetchone()[0]

    def tree(self, parent, columns, rows):
        wrap = tk.Frame(parent, bg=THEME['bg'])
        wrap.pack(fill='both', expand=True, pady=8)
        tree = ttk.Treeview(wrap, columns=columns, show='headings', height=12)
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=max(90, 850 // len(columns)), anchor='w')
        yscroll = ttk.Scrollbar(wrap, orient='vertical', command=tree.yview)
        xscroll = ttk.Scrollbar(wrap, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        tree.pack(side='top', fill='both', expand=True)
        xscroll.pack(side='bottom', fill='x')
        yscroll.pack(side='right', fill='y')
        for row in rows:
            tree.insert('', 'end', values=row)
        return tree

    def donor_nav(self):
        return [('Dashboard', self.donor_dashboard), ('Search Donors', self.search_donors),
                ('My Profile', self.profile)]

    def donor_dashboard(self):
        content = self.shell('Donor Dashboard', self.donor_nav())
        self.heading(content, 'Your Dashboard', 'Manage your donor details and search for eligible contacts.')
        self.stats(content, [('My Donation Records', self.count('DonationRecords', 'donor_id=?', (self.user[0],))),
                             ('Available Donors', self.count('Donors', 'active=1 AND available=1')),
                             ('Blood Groups', 8)])
        self.lbl(content, 'Thank you for supporting voluntary blood donation. Donation eligibility and timing must always be confirmed by qualified blood-bank staff.',
                 10, fg=THEME['muted']).pack(anchor='w', pady=15)
        self.btn(content, 'Need blood for someone? Open Public Blood Request', self.public_request, THEME['green']).pack(anchor='w', pady=8)

    def search_donors(self):
        content = self.shell('Search Donors', self.donor_nav())
        self.heading(content, 'Find Donors', 'Only active donors who consented to contact sharing are shown.')
        bar = tk.Frame(content, bg=THEME['bg'])
        bar.pack(fill='x')
        self.lbl(bar, 'Blood group', 9).pack(side='left')
        blood = ttk.Combobox(bar, values=['All'] + BLOOD_GROUPS, state='readonly', width=10)
        blood.set('All')
        blood.pack(side='left', padx=7)
        self.lbl(bar, 'City', 9).pack(side='left')
        city = self.entry(bar, width=22)
        city.pack(side='left', padx=7)
        holder = tk.Frame(content, bg=THEME['bg'])
        holder.pack(fill='both', expand=True)

        def load():
            for widget in holder.winfo_children():
                widget.destroy()
            with get_connection() as con:
                rows = con.execute('''SELECT name,blood_group,city,phone FROM Donors
                    WHERE active=1 AND available=1 AND share_contact=1
                    AND (?='All' OR blood_group=?) AND city LIKE ?''',
                    (blood.get(), blood.get(), '%' + city.get().strip() + '%')).fetchall()
            self.tree(holder, ('Name', 'Blood Group', 'City', 'Contact'), rows)
        self.btn(bar, 'Search', load).pack(side='left', padx=8)
        load()

    def profile(self):
        content = self.shell('My Profile', self.donor_nav())
        self.heading(content, 'Profile', 'View your registered details.')
        with get_connection() as con:
            row = con.execute('''SELECT name,age,gender,phone,email,blood_group,city,address,available
                FROM Donors WHERE donor_id=?''', (self.user[0],)).fetchone()
        for label, value in zip(['Name', 'Age', 'Gender', 'Phone', 'Email', 'Blood Group', 'City', 'Address', 'Available'], row):
            self.lbl(content, f'{label}: {value}', 11).pack(anchor='w', pady=5)
        self.btn(content, 'Toggle Availability', self.toggle_availability).pack(anchor='w', pady=12)

    def toggle_availability(self):
        with get_connection() as con:
            con.execute('UPDATE Donors SET available=1-available WHERE donor_id=?', (self.user[0],))
        self.profile()

    def admin_nav(self):
        return [('Dashboard', self.admin_dashboard), ('Manage Donors', self.manage_donors),
                ('Blood Requests', self.manage_requests), ('Inventory', self.inventory),
                ('Donation Records', self.donations), ('Reports', self.reports)]

    def admin_dashboard(self):
        content = self.shell('Admin Dashboard', self.admin_nav())
        self.heading(content, 'Administration Overview', 'Manage donor records, public blood requests and administrative inventory records.')
        self.stats(content, [('Registered Donors', self.count('Donors')),
                             ('Blood Requests', self.count('BloodRequests')),
                             ('Pending Requests', self.count('BloodRequests', "status='Pending'")),
                             ('Donation Records', self.count('DonationRecords'))])
        with get_connection() as con:
            rows = con.execute('SELECT blood_group,units FROM BloodInventory ORDER BY blood_group').fetchall()
        self.lbl(content, 'Blood inventory summary (administrative record only)', 11, True).pack(anchor='w', pady=(15, 0))
        self.tree(content, ('Blood Group', 'Recorded Units'), rows)

    def manage_donors(self):
        content = self.shell('Manage Donors', self.admin_nav())
        self.heading(content, 'Donor Management', 'Review and deactivate donor accounts.')
        with get_connection() as con:
            rows = con.execute('SELECT donor_id,name,age,phone,email,blood_group,city,available,active FROM Donors').fetchall()
        tree = self.tree(content, ('ID', 'Name', 'Age', 'Phone', 'Email', 'Group', 'City', 'Available', 'Active'), rows)

        def deactivate():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning('Select', 'Select a donor first.')
                return
            donor_id = tree.item(selection[0])['values'][0]
            with get_connection() as con:
                con.execute('UPDATE Donors SET active=0 WHERE donor_id=?', (donor_id,))
            self.manage_donors()
        self.btn(content, 'Deactivate Selected Donor', deactivate).pack(anchor='w', pady=7)

    def manage_requests(self):
        content = self.shell('Blood Requests', self.admin_nav())
        self.heading(content, 'Request Management', 'Public requests can be submitted without donor registration or login.')
        with get_connection() as con:
            rows = con.execute('''SELECT request_id,requester_name,patient_name,contact,blood_group,
                hospital,city,units,urgency,request_date,status FROM BloodRequests ORDER BY request_id DESC''').fetchall()
        tree = self.tree(content, ('ID', 'Requester', 'Patient', 'Contact', 'Group', 'Hospital', 'City', 'Units', 'Urgency', 'Date', 'Status'), rows)

        def update(status):
            selection = tree.selection()
            if not selection:
                messagebox.showwarning('Select', 'Select a request first.')
                return
            request_id = tree.item(selection[0])['values'][0]
            with get_connection() as con:
                con.execute('UPDATE BloodRequests SET status=? WHERE request_id=?', (status, request_id))
            self.manage_requests()
        controls = tk.Frame(content, bg=THEME['bg'])
        controls.pack(anchor='w')
        self.btn(controls, 'Approve', lambda: update('Approved'), THEME['green']).pack(side='left', padx=4)
        self.btn(controls, 'Reject', lambda: update('Rejected'), THEME['dark']).pack(side='left', padx=4)
        self.btn(controls, 'Mark Completed', lambda: update('Completed')).pack(side='left', padx=4)

    def inventory(self):
        content = self.shell('Blood Inventory', self.admin_nav())
        self.heading(content, 'Inventory Management', 'Administrative stock records only; not a substitute for blood-bank testing or release.')
        with get_connection() as con:
            rows = con.execute('SELECT blood_group,units,updated_at FROM BloodInventory ORDER BY blood_group').fetchall()
        self.tree(content, ('Blood Group', 'Recorded Units', 'Last Updated'), rows)
        row = tk.Frame(content, bg=THEME['bg'])
        row.pack(anchor='w', pady=8)
        group = ttk.Combobox(row, values=BLOOD_GROUPS, state='readonly', width=8)
        group.set('A+')
        group.pack(side='left', padx=5)
        units = self.entry(row, width=8)
        units.pack(side='left', padx=5)
        reason = self.entry(row, width=22)
        reason.pack(side='left', padx=5)
        self.lbl(row, 'Reason', 8).pack(side='left')

        def adjust():
            try:
                change = int(units.get())
                why = reason.get().strip()
                if change == 0 or not why:
                    raise ValueError('Enter a non-zero unit change and reason.')
                with get_connection() as con:
                    old = con.execute('SELECT units FROM BloodInventory WHERE blood_group=?', (group.get(),)).fetchone()[0]
                    if old + change < 0:
                        raise ValueError('Recorded units cannot become negative.')
                    con.execute('UPDATE BloodInventory SET units=?,updated_at=CURRENT_TIMESTAMP WHERE blood_group=?',
                                (old + change, group.get()))
                    con.execute('INSERT INTO InventoryTransactions(blood_group,change_units,reason) VALUES(?,?,?)',
                                (group.get(), change, why))
                self.inventory()
            except Exception as exc:
                messagebox.showerror('Inventory update', str(exc))
        self.btn(row, 'Adjust Units (+/-)', adjust).pack(side='left', padx=5)

    def donations(self):
        content = self.shell('Donation Records', self.admin_nav())
        self.heading(content, 'Donation Records', 'Record and verify donations entered by authorized staff.')
        with get_connection() as con:
            rows = con.execute('''SELECT d.donation_id,a.name,a.blood_group,d.donation_date,d.units,d.centre,d.verified
                FROM DonationRecords d JOIN Donors a ON a.donor_id=d.donor_id ORDER BY d.donation_id DESC''').fetchall()
        tree = self.tree(content, ('ID', 'Donor', 'Group', 'Date', 'Units', 'Centre', 'Verified'), rows)
        row = tk.Frame(content, bg=THEME['bg'])
        row.pack(anchor='w', pady=8)
        donor_id = self.entry(row, width=7); donor_id.pack(side='left', padx=4)
        donation_date = self.entry(row, width=11); donation_date.insert(0, str(date.today())); donation_date.pack(side='left', padx=4)
        units = self.entry(row, width=6); units.pack(side='left', padx=4)
        centre = self.entry(row, width=16); centre.pack(side='left', padx=4)
        self.lbl(row, 'Donor ID / Date / Units / Centre', 8).pack(side='left')

        def add():
            try:
                donor = int(donor_id.get()); count = int(units.get())
                day = donation_date.get().strip(); location = centre.get().strip()
                if count < 1 or not day or not location:
                    raise ValueError('Enter valid date, positive units and centre.')
                with get_connection() as con:
                    con.execute('INSERT INTO DonationRecords(donor_id,donation_date,units,centre) VALUES(?,?,?,?)',
                                (donor, day, count, location))
                self.donations()
            except Exception as exc:
                messagebox.showerror('Donation record', str(exc))

        def verify():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning('Select', 'Select a donation record.')
                return
            with get_connection() as con:
                con.execute('UPDATE DonationRecords SET verified=1 WHERE donation_id=?',
                            (tree.item(selection[0])['values'][0],))
            self.donations()
        self.btn(row, 'Add Record', add).pack(side='left', padx=4)
        self.btn(row, 'Verify Selected', verify, THEME['green']).pack(side='left', padx=4)

    def reports(self):
        content = self.shell('Reports', self.admin_nav())
        self.heading(content, 'Reports', 'Export donors, public blood requests, inventory or donation records to CSV.')
        choices = ['Donors', 'BloodRequests', 'BloodInventory', 'DonationRecords']
        table_box = ttk.Combobox(content, values=choices, state='readonly')
        table_box.set('Donors')
        table_box.pack(anchor='w', pady=8)

        def export():
            table = table_box.get()
            path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files', '*.csv')],
                                                initialfile=table + '.csv')
            if not path:
                return
            with get_connection() as con:
                cursor = con.execute(f'SELECT * FROM {table}')
                rows = cursor.fetchall()
                headers = [description[0] for description in cursor.description]
            with open(path, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(headers)
                writer.writerows(rows)
            messagebox.showinfo('Export complete', 'Report saved successfully.')
        self.btn(content, 'Export Selected Report to CSV', export).pack(anchor='w', pady=8)


if __name__ == '__main__':
    init_db()
    BloodBridge().mainloop()
