"""CampusStage desktop interface."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from decimal import Decimal
from backend.services import MusicService

BG = '#f4f5fa'
INK = '#20233b'
MUTED = '#6c7189'
PURPLE = '#6554d9'
NAV = '#202039'


class CampusStageApp:
    def __init__(self, root, service):
        self.root, self.service = root, service
        self.user_id = None
        self.role = 'Attendee'
        self.username = ''
        self.notice = ''
        root.title('CampusStage • Live music, closer to you')
        root.geometry('1220x820')
        root.minsize(1060, 760)
        root.configure(bg=BG)
        root.option_add('*Font', ('Helvetica', 13))
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('TButton', padding=(16, 11), background='white', foreground=INK, borderwidth=0)
        style.map('TButton', background=[('active', '#e9e6fb')])
        style.configure('Primary.TButton', background=PURPLE, foreground='white')
        style.map('Primary.TButton', background=[('active', '#5142bd')])
        style.configure('Nav.TButton', background=NAV, foreground='#d2d2e5', anchor='w', padding=(18, 13))
        style.map('Nav.TButton', background=[('active', '#363451')])
        style.configure('Active.TButton', background='#454064', foreground='white', anchor='w', padding=(18, 13))
        style.configure('TEntry', padding=9, fieldbackground='white', foreground=INK, borderwidth=1, relief='flat')
        style.configure('TCombobox', padding=8, fieldbackground='white', foreground=INK)
        style.configure('Treeview', background='white', fieldbackground='white', foreground=INK, rowheight=44, borderwidth=0)
        style.configure('Treeview.Heading', background='#ececf5', foreground=MUTED, padding=12, font=('Helvetica', 11, 'bold'), relief='flat', borderwidth=0)
        style.map('Treeview', background=[('selected', '#e6e1ff')], foreground=[('selected', INK)])
        self.welcome()

    def label(self, parent, text, size=13, color=INK, bold=False, bg=None, **kw):
        return tk.Label(parent, text=text, bg=bg or parent.cget('bg'), fg=color,
                        font=('Helvetica', size, 'bold' if bold else 'normal'), **kw)

    def button(self, parent, text, command, primary=False):
        return ttk.Button(parent, text=text, command=lambda: self.run(command),
                          style='Primary.TButton' if primary else 'TButton')

    def run(self, command):
        try:
            command()
        except Exception as error:
            messagebox.showerror('Something went wrong', str(error), parent=self.root)

    def clear(self):
        self.root.unbind('<Return>')
        for widget in self.root.winfo_children():
            widget.destroy()

    def auth_layout(self, title, subtitle):
        self.clear()
        hero = tk.Frame(self.root, bg=NAV, width=360)
        hero.pack(side='left', fill='y')
        hero.pack_propagate(False)
        self.label(hero, '◉  CampusStage', 25, 'white', True).pack(anchor='w', padx=32, pady=(44, 90))
        self.label(hero, 'Good music.\nGreat company.', 32, 'white', True, justify='left').pack(anchor='w', padx=32)
        self.label(hero, 'Your next live experience\nis closer than you think.', 16, '#c1bedb', justify='left').pack(anchor='w', padx=32, pady=22)
        art = tk.Canvas(hero, width=280, height=150, bg=NAV, highlightthickness=0)
        art.pack(pady=32)
        for i, height in enumerate([24, 48, 80, 116, 65, 98, 140, 102, 58, 88, 42, 22]):
            art.create_line(16+i*23, 75-height/2, 16+i*23, 75+height/2, fill=['#a398ff','#7162da','#d9d3ff'][i%3], width=12, capstyle='round')
        self.label(hero, 'DISCOVER  /  CONNECT  /  EXPERIENCE', 10, '#b4afcf').pack(side='bottom', pady=35)
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(side='left', fill='both', expand=True, padx=54, pady=48)
        self.label(outer, 'YOUR CAMPUS. YOUR STAGE.', 10, PURPLE, True).pack(anchor='w', pady=(0, 16))
        self.label(outer, title, 30, bold=True).pack(anchor='w')
        self.label(outer, subtitle, 13, MUTED, wraplength=450, justify='left').pack(anchor='w', pady=(10, 28))
        return outer

    def field(self, parent, title, value='', secret=False):
        self.label(parent, title, 12, MUTED, True).pack(anchor='w', pady=(10, 6))
        entry = ttk.Entry(parent, show='•' if secret else '')
        entry.insert(0, str(value))
        entry.pack(fill='x')
        return entry

    def choice(self, parent, title, values):
        self.label(parent, title, 12, MUTED, True).pack(anchor='w', pady=(10, 6))
        box = ttk.Combobox(parent, values=values, state='readonly')
        box.pack(fill='x')
        if values:
            box.current(0)
        return box

    def welcome(self):
        self.user_id = None
        box = self.auth_layout('Welcome back.', 'Discover live events, find your favorite artists, and keep every ticket in one place.')
        role = self.choice(box, 'I’m signing in as', ['Attendee', 'Organizer'])
        username = self.field(box, 'Username')
        password = self.field(box, 'Password', secret=True)
        error = self.label(box, '', 12, '#b4435d')
        error.pack(anchor='w', pady=10)
        def submit():
            result = self.service.login(role.get(), username.get().strip(), password.get())
            if not result:
                error.config(text='Check your username and password, then try again.')
                return
            self.role, self.user_id, self.username = role.get(), result[0], username.get().strip()
            self.dashboard()
        self.button(box, 'Sign in  →', submit, True).pack(fill='x', pady=(0, 12))
        self.button(box, 'Create an account', self.register).pack(fill='x')
        username.focus_set()
        self.root.bind('<Return>', lambda event: self.run(submit))

    def register(self):
        box = self.auth_layout('Find your people.', 'Create an account and make room for more live music.')
        role = self.choice(box, 'Account type', ['Attendee', 'Organizer'])
        fields = [self.field(box, name, secret=name=='Password') for name in ['Username', 'Password', 'Full name', 'Email']]
        def submit():
            values = [f.get().strip() if i != 1 else f.get() for i, f in enumerate(fields)]
            if not all(values):
                raise ValueError('Please complete every field.')
            self.service.register(role.get(), *values)
            messagebox.showinfo('You’re all set', 'Account created. You can now sign in.', parent=self.root)
            self.welcome()
        self.button(box, 'Create account', submit, True).pack(fill='x', pady=(20, 10))
        self.button(box, '← Back to sign in', self.welcome).pack(fill='x')

    def flash(self, text):
        self.notice = text

    def shell(self, title, subtitle, active='Overview'):
        self.clear()
        nav = tk.Frame(self.root, bg=NAV, width=214)
        nav.pack(side='left', fill='y')
        nav.pack_propagate(False)
        self.label(nav, '◉ CampusStage', 20, 'white', True).pack(anchor='w', padx=20, pady=(30, 6))
        self.label(nav, self.role.upper()+' SPACE', 10, '#a9a4c8').pack(anchor='w', padx=23, pady=(0, 32))
        items = [('Overview', self.dashboard)]
        if self.role == 'Attendee':
            items += [('Discover events', self.events), ('Artists', self.artists), ('Venues', self.venues), ('My tickets', self.tickets), ('Book a ticket', self.purchase)]
        else:
            items += [('Manage events', lambda: self.edit('event')), ('Manage artists', lambda: self.edit('artist')), ('Manage venues', lambda: self.edit('venue')), ('Venue insights', self.insights), ('Remove an event', self.remove)]
        for name, action in items:
            ttk.Button(nav, text=name, style='Active.TButton' if name==active else 'Nav.TButton', command=lambda fn=action: self.run(fn)).pack(fill='x', padx=12, pady=3)
        self.button(nav, 'Sign out', self.welcome).pack(side='bottom', fill='x', padx=18, pady=22)
        self.label(nav, '@'+self.username, 12, '#c1bedb').pack(side='bottom', anchor='w', padx=23)
        body = tk.Frame(self.root, bg=BG)
        body.pack(side='left', fill='both', expand=True, padx=32, pady=30)
        self.label(body, 'CAMPUSSTAGE  /  '+active.upper(), 10, PURPLE, True).pack(anchor='w')
        self.label(body, title, 29, bold=True).pack(anchor='w', pady=(18, 7))
        self.label(body, subtitle, 13, MUTED, wraplength=740, justify='left').pack(anchor='w', pady=(0, 24))
        if self.notice:
            self.label(body, '✓  '+self.notice, 12, '#216b51', bg='#e2f3eb', anchor='w', padx=16, pady=12).pack(fill='x', pady=(0, 16))
            self.notice = ''
        return body

    @staticmethod
    def display(value):
        if isinstance(value, datetime):
            return value.strftime('%b %d, %Y · %I:%M %p')
        if isinstance(value, Decimal):
            return f'${value:,.2f}'
        return str(value) if value not in (None, '') else '—'

    def table(self, parent, columns, rows, search=True):
        rows = list(rows)
        if search:
            bar = tk.Frame(parent, bg=BG)
            bar.pack(fill='x', pady=(0, 12))
            query = tk.StringVar()
            self.label(bar, 'Search', 12, MUTED).pack(side='left', padx=(0, 12))
            ttk.Entry(bar, textvariable=query).pack(side='left', fill='x', expand=True)
        frame = tk.Frame(parent, bg='white')
        frame.pack(fill='both', expand=True)
        tree = ttk.Treeview(frame, columns=[str(i) for i in range(len(columns))], show='headings', height=7)
        for i, heading in enumerate(columns):
            tree.heading(str(i), text=heading)
            tree.column(str(i), width=180 if i==0 else 150, minwidth=100)
        vs = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        hs = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        tree.grid(row=0, column=0, sticky='nsew')
        vs.grid(row=0, column=1, sticky='ns')
        hs.grid(row=1, column=0, sticky='ew')
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        tree.tag_configure('alternate', background='#f8f8fc')
        count = self.label(parent, '', 11, MUTED)
        count.pack(anchor='w', pady=(10, 0))
        def render(*_):
            tree.delete(*tree.get_children())
            needle = query.get().casefold() if search else ''
            filtered = [row for row in rows if needle in ' '.join(self.display(v) for v in row).casefold()]
            for i, row in enumerate(filtered):
                tree.insert('', 'end', values=[self.display(v) for v in row], tags=('alternate',) if i%2 else ())
            count.config(text=f'{len(filtered)} results' if filtered else 'Nothing here yet. Try another search or explore a different section.')
        if search:
            query.trace_add('write', render)
        render()
        return tree

    def dashboard(self):
        events = self.service.list_available_events()
        artists = self.service.list_artists()
        venues = self.service.list_venues()
        body = self.shell(f'Hello, {self.username}.', 'A little live music goes a long way. Here’s what’s happening on your stage.')
        cards = tk.Frame(body, bg=BG)
        cards.pack(fill='x', pady=(0, 24))
        for i, (number, caption) in enumerate([(len(events), 'Upcoming events'), (len(artists), 'Artists on the lineup'), (len(venues), 'Places to connect')]):
            cards.columnconfigure(i, weight=1)
            card = tk.Frame(cards, bg='white', padx=20, pady=18)
            card.grid(row=0, column=i, sticky='ew', padx=(0, 12 if i<2 else 0))
            self.label(card, str(number), 30, PURPLE, True).pack(anchor='w')
            self.label(card, caption, 12, MUTED).pack(anchor='w', pady=(5, 0))
        line = tk.Frame(body, bg=BG)
        line.pack(fill='x', pady=(0, 16))
        self.label(line, 'On the calendar', 18, bold=True).pack(side='left')
        self.button(line, 'Book a ticket  →' if self.role=='Attendee' else 'Export events', self.purchase if self.role=='Attendee' else self.export, True).pack(side='right')
        if events:
            featured = events[0]
            banner = tk.Frame(body, bg=NAV, padx=24, pady=20)
            banner.pack(fill='x', pady=(0, 18))
            self.label(banner, 'NEXT ON CAMPUS  /  '+featured[2].strftime('%b %d').upper(), 10, '#bdb3ff', True).pack(anchor='w')
            self.label(banner, featured[1], 24, 'white', True).pack(anchor='w', pady=(8, 5))
            self.label(banner, featured[3]+'  ·  '+featured[6], 12, '#d6d2e8').pack(anchor='w')
        self.table(body, ['Event', 'Date & time', 'Venue'], [(r[1],r[2],r[3]) for r in events])

    def scroll_area(self, parent):
        outer = tk.Frame(parent, bg=BG)
        outer.pack(fill='both', expand=True)
        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient='vertical', command=canvas.yview)
        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        canvas.configure(yscrollcommand=scrollbar.set)
        content = tk.Frame(canvas, bg=BG)
        window = canvas.create_window((0,0), window=content, anchor='nw')
        content.bind('<Configure>', lambda event: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>', lambda event: canvas.itemconfigure(window, width=event.width))
        def wheel(event):
            if event.delta:
                canvas.yview_scroll(-1 if event.delta>0 else 1, 'units')
        # Scope wheel events to this screen; destroying it removes the binding.
        def bind_wheel(widget):
            widget.bind('<MouseWheel>', wheel)
            for child in widget.winfo_children():
                bind_wheel(child)
        content.bind_wheel = lambda: bind_wheel(content)
        return content

    def events(self):
        rows = self.service.list_available_events()
        body = self.shell('Find your next live moment.', 'The lineup is calling. Explore upcoming shows and reserve your spot.', 'Discover events')
        filters = tk.Frame(body, bg=BG)
        filters.pack(fill='x', pady=(0, 18))
        query = tk.StringVar()
        self.label(filters, 'Search the lineup', 12, MUTED).pack(side='left', padx=(0,12))
        ttk.Entry(filters, textvariable=query).pack(side='left', fill='x', expand=True, padx=(0,12))
        self.button(filters, 'By artist', lambda: self.filtered_events('artist')).pack(side='left', padx=(0,8))
        self.button(filters, 'By venue', lambda: self.filtered_events('venue')).pack(side='left')
        area = self.scroll_area(body)
        def render(*_):
            for child in area.winfo_children():
                child.destroy()
            filtered = [r for r in rows if query.get().casefold() in ' '.join(str(v) for v in (r[1],r[3],r[6])).casefold()]
            if not filtered:
                self.label(area, 'No shows found', 22, bold=True).pack(pady=(60,12))
                self.label(area, 'Try another artist, venue or event name.', 13, MUTED).pack()
            for row in filtered:
                card = tk.Frame(area, bg='white', padx=20, pady=20, highlightbackground='#e4e3ef', highlightthickness=1)
                card.pack(fill='x', pady=(0,14), padx=(0,10))
                badge = tk.Frame(card, bg='#eeeafa', padx=15, pady=12)
                badge.pack(side='left', padx=(0,20))
                self.label(badge, row[2].strftime('%b').upper(), 11, PURPLE, True).pack()
                self.label(badge, row[2].strftime('%d'), 28, PURPLE, True).pack()
                action = tk.Frame(card, bg='white')
                action.pack(side='right', padx=(16,0))
                self.label(action, 'Free entry' if row[4]==0 else self.display(row[4]), 22, bold=True).pack(anchor='e')
                self.label(action, f'{row[5]:,} spots left' if row[5] else 'Sold out', 11, MUTED).pack(anchor='e', pady=5)
                button = self.button(action, 'View & book  →', lambda ident=row[0]: self.purchase(ident), True)
                button.pack(pady=(6,0))
                if not row[5]:
                    button.state(['disabled'])
                info = tk.Frame(card, bg='white')
                info.pack(side='left', fill='both', expand=True)
                self.label(info, row[1], 20, bold=True, anchor='w').pack(anchor='w')
                self.label(info, row[6], 12, PURPLE, wraplength=360, justify='left').pack(anchor='w', pady=(6,10))
                self.label(info, row[3], 12, MUTED, wraplength=360, justify='left').pack(anchor='w')
                self.label(info, row[2].strftime('%A · %I:%M %p'), 11, MUTED).pack(anchor='w', pady=(5,0))
            area.bind_wheel()
        query.trace_add('write', render)
        render()

    def filtered_events(self, kind):
        body = self.shell('Explore by '+kind+'.', 'Choose a '+kind+' to see their events.', 'Discover events')
        rows = self.service.list_artist_choices() if kind=='artist' else self.service.list_venue_choices()
        if not rows:
            self.label(body, 'No options available yet.').pack()
            return
        choice = self.choice(body, kind.title(), [r[1] for r in rows])
        results = tk.Frame(body, bg=BG)
        results.pack(fill='both', expand=True, pady=20)
        def refresh(*_):
            for child in results.winfo_children():
                child.destroy()
            identifier = rows[choice.current()][0]
            data = self.service.events_by_artist(identifier) if kind=='artist' else self.service.events_by_venue(identifier)
            self.table(results, ['Artist', 'Event', 'Date & time', 'Venue'] if kind=='artist' else ['Venue', 'Event', 'Date & time'], data)
        choice.bind('<<ComboboxSelected>>', lambda event: self.run(refresh))
        refresh()

    def artists(self, popular=False):
        body = self.shell('Meet the lineup.', 'Find a familiar favorite or discover your next obsession.', 'Artists')
        self.button(body, 'Show all artists' if popular else 'Popular artists · 2+ events', lambda: self.artists(not popular)).pack(anchor='w', pady=(0, 18))
        self.table(body, ['Artist', 'Genre'], self.service.popular_artists() if popular else self.service.list_artists())

    def venues(self):
        body = self.shell('Every stage has a story.', 'Explore the spaces bringing your campus together.', 'Venues')
        self.table(body, ['Venue', 'Address', 'City', 'State', 'Capacity'], self.service.list_venues())

    def tickets(self, history=False):
        rows = self.service.list_my_tickets(self.user_id)
        upcoming = [row for row in rows if row[1]>datetime.now()]
        body = self.shell('Your tickets, all together.', 'Upcoming plans at a glance. Your past reservations stay in ticket history.', 'My tickets')
        actions = tk.Frame(body, bg=BG)
        actions.pack(fill='x', pady=(0,18))
        self.label(actions, f'{len(upcoming)} upcoming ticket'+('' if len(upcoming)==1 else 's'), 17, bold=True).pack(side='left')
        self.button(actions, 'Show upcoming' if history else 'Ticket history', lambda: self.tickets(not history)).pack(side='right', padx=(10,0))
        self.button(actions, 'Export all tickets', self.export).pack(side='right')
        shown = [r for r in rows if r[1]<=datetime.now()] if history else upcoming
        self.table(body, ['Event', 'Date & time', 'Venue', 'Price', 'Tier'], shown)

    def purchase(self, event_id=None):
        body = self.shell('Your next night out.', 'Review your reservation. Ticket prices are set by the event.', 'Book a ticket')
        rows = self.service.list_available_events()
        if not rows:
            self.label(body, 'No upcoming events are available. Check back soon.').pack(anchor='w')
            return
        box = tk.Frame(body, bg='white', padx=28, pady=24)
        box.pack(fill='x')
        choice = self.choice(box, 'Choose your event', [r[1] for r in rows])
        if event_id is not None:
            choice.current(next((i for i,r in enumerate(rows) if r[0]==event_id),0))
        details = tk.Frame(box, bg='white')
        details.pack(fill='x', pady=18)
        def submit():
            button.state(['disabled'])
            try:
                ticket_id = self.service.purchase_ticket(rows[choice.current()][0], self.user_id)
            except Exception:
                button.state(['!disabled'])
                raise
            self.flash(f'Reservation confirmed · Ticket #{ticket_id}. You’re on the list!')
            self.tickets()
        button = self.button(box, 'Confirm reservation  →', submit, True)
        button.pack(fill='x', pady=(12,0))
        def refresh(*_):
            for child in details.winfo_children():
                child.destroy()
            row = rows[choice.current()]
            self.label(details, row[1], 26, bold=True).pack(anchor='w')
            self.label(details, row[6], 13, PURPLE, wraplength=650, justify='left').pack(anchor='w', pady=(6,20))
            for label, value in [('When',self.display(row[2])),('Where',row[3]),('Admission','General admission · 1 ticket'),('Availability',f'{row[5]:,} spots remaining')]:
                line = tk.Frame(details, bg='white')
                line.pack(fill='x', pady=6)
                self.label(line, label, 12, MUTED, width=14, anchor='w').pack(side='left')
                self.label(line, value, 13, bold=True).pack(side='left')
            ttk.Separator(details).pack(fill='x', pady=20)
            self.label(details, 'Ticket price  '+('FREE' if row[4]==0 else self.display(row[4])), 24, PURPLE, True).pack(anchor='w')
            self.label(details, 'Demo reservation only · No payment is collected.', 11, MUTED).pack(anchor='w', pady=(8,0))
            button.state(['!disabled'] if row[5] else ['disabled'])
        choice.bind('<<ComboboxSelected>>', refresh)
        refresh()

    def edit(self, kind):
        plural = {'event':'events', 'artist':'artists', 'venue':'venues'}[kind]
        rows = getattr(self.service, 'list_editable_'+plural)()
        body = self.shell('Make the details count.', 'Select a '+kind+' and update its information.', 'Manage '+plural)
        if not rows:
            self.label(body, 'Nothing available to edit yet.').pack(anchor='w')
            return
        choice = self.choice(body, kind.title(), [r[1] for r in rows])
        labels = {'event':['Event name', 'Date & time (YYYY-MM-DD HH:MM:SS)'], 'artist':['Artist name', 'Genre'], 'venue':['Address', 'City', 'State', 'Capacity']}[kind]
        fields = [self.field(body, label) for label in labels]
        def populate(*_):
            row = rows[choice.current()]
            if kind=='venue':
                details = self.service.venue_details(row[0])
            else:
                details = row[1:]
            for entry, value in zip(fields, details):
                entry.delete(0, 'end')
                entry.insert(0, str(value or ''))
        choice.bind('<<ComboboxSelected>>', lambda event: self.run(populate))
        populate()
        def save():
            values = [f.get().strip() for f in fields]
            identifier = rows[choice.current()][0]
            if kind in ('event', 'artist') and not all(values):
                raise ValueError('Please complete every field.')
            if kind=='event':
                datetime.fromisoformat(values[1])
                self.service.update_event(*values, identifier)
            elif kind=='artist':
                self.service.update_artist(*values, identifier)
            else:
                capacity = int(values[3])
                if capacity <= 0 or not values[0]:
                    raise ValueError('Enter an address and a positive capacity.')
                self.service.update_venue(*values[:3], capacity, identifier)
            self.flash(kind.title()+' information saved successfully.')
            self.edit(kind)
        self.button(body, 'Save changes', save, True).pack(anchor='w', pady=22)

    def insights(self):
        body = self.shell('A view from every venue.', 'See how live events are distributed across campus.', 'Venue insights')
        self.table(body, ['Venue', 'Event count'], self.service.event_count_by_venue())

    def remove(self):
        body = self.shell('Keep the calendar current.', 'Removed events are hidden from discovery and ticket listings.', 'Remove an event')
        rows = self.service.list_editable_events()
        if not rows:
            self.label(body, 'There are no events to remove.').pack(anchor='w')
            return
        choice = self.choice(body, 'Event to remove', [r[1] for r in rows])
        def submit():
            row = rows[choice.current()]
            if messagebox.askyesno('Remove event?', f'Remove “{row[1]}” from the calendar?', parent=self.root):
                self.service.delete_event(row[0])
                self.flash('Event removed from the calendar.')
                self.remove()
        self.button(body, 'Remove selected event', submit).pack(anchor='w', pady=24)

    def export(self):
        directory = filedialog.askdirectory(title='Choose where to save your CSV', parent=self.root)
        if not directory:
            return
        path = self.service.export_tickets(self.user_id, directory) if self.role=='Attendee' else self.service.export_events(directory)
        messagebox.showinfo('Export complete' if path else 'No data', f'Saved to {path}' if path else 'There is nothing to export yet.', parent=self.root)


def main():
    root = tk.Tk()
    service = None
    try:
        service = MusicService()
        CampusStageApp(root, service)
        root.mainloop()
    except Exception as error:
        messagebox.showerror('Unable to open CampusStage', str(error), parent=root)
    finally:
        if service:
            service.close()
        try:
            root.destroy()
        except tk.TclError:
            pass


if __name__ == '__main__':
    main()
