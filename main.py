"""Pomodoro study app for CS361 Milestone 1"""
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

from study_data import StudyData
from timer import Timer


class PomodoroApp:
    def __init__(self, root, data_folder=None):
        self.root = root
        self.root.title('Pomodoro Study App')
        self.root.geometry('760x620')
        self.root.minsize(700, 580)
        folder = data_folder if data_folder is not None else Path(__file__).resolve().parent / 'data'
        self.data = StudyData(folder)
        self.timer = Timer()
        self.screen = 'Timer'
        self.previous_screen = 'Timer'
        self.pending_session = None
        self.session_minutes = 0
        self.message = tk.StringVar(value='Ready to study.')
        self.time_text = tk.StringVar()
        self.phase_text = tk.StringVar()
        self.settings_message = tk.StringVar()
        self.study_input = tk.StringVar()
        self.break_input = tk.StringVar()
        style = ttk.Style()
        style.configure('TButton', padding=7)
        style.configure('Title.TLabel', font=('Arial', 20, 'bold'))
        style.configure('Clock.TLabel', font=('Arial', 48, 'bold'))
        outer = ttk.Frame(root, padding=20)
        outer.pack(fill='both', expand=True)
        ttk.Label(outer, text='Pomodoro Study App', style='Title.TLabel').pack(anchor='w')
        navigation = ttk.Frame(outer)
        navigation.pack(fill='x', pady=(16, 12))
        self.nav_buttons = {}
        for name in ('Timer', 'Settings', 'History', 'Help'):
            button = ttk.Button(navigation, text=name, command=lambda n=name: self.show(n))
            button.pack(side='left', padx=(0, 8))
            self.nav_buttons[name] = button
        self.content = ttk.Frame(outer)
        self.content.pack(fill='both', expand=True)
        self.frames = {}
        for name in self.nav_buttons:
            self.frames[name] = ttk.Frame(self.content)
        self.build_timer()
        self.build_settings()
        self.build_history()
        self.build_help()
        self.show('Timer')
        self.root.protocol('WM_DELETE_WINDOW', self.close)
        self.tick()

    def label(self, frame, text):
        widget = ttk.Label(frame, text=text, wraplength=670, justify='left')
        widget.pack(anchor='w', pady=5)
        return widget

    def build_timer(self):
        frame = self.frames['Timer']
        self.label(frame, 'Study in small blocks and keep a record of your work.')
        self.duration_label = self.label(frame, '')
        self.label(frame, 'Keep the app open. Closing it ends an unfinished timer.')
        ttk.Label(frame, textvariable=self.phase_text, font=('Arial', 16)).pack(pady=(18, 0))
        ttk.Label(frame, textvariable=self.time_text, style='Clock.TLabel').pack(pady=8)
        self.action = ttk.Button(frame, text='Start study', command=self.timer_action)
        self.action.pack(pady=8)
        ttk.Label(frame, textvariable=self.message, wraplength=670).pack(pady=10)
        self.retry = ttk.Button(frame, text='Retry saving study session', command=self.retry_save)

    def build_settings(self):
        frame = self.frames['Settings']
        self.label(frame, 'Choose your study and break times. Changes apply after you click Save.')
        self.edit_widgets = []
        for text, variable in [('Study time (minutes) — 1 to 120', self.study_input),
                               ('Break time (minutes) — 1 to 60', self.break_input)]:
            self.label(frame, text)
            entry = ttk.Entry(frame, textvariable=variable, width=16)
            entry.pack(anchor='w', pady=(0, 8))
            self.edit_widgets.append(entry)
        presets = ttk.Frame(frame)
        presets.pack(anchor='w', pady=10)
        for study, rest in ((25, 5), (50, 10)):
            button = ttk.Button(presets, text=f'{study} / {rest} min',
                                command=lambda s=study, b=rest: self.preset(s, b))
            button.pack(side='left', padx=(0, 8))
            self.edit_widgets.append(button)
        self.label(frame, 'Choose a preset or type your own times. Then click Save.')
        buttons = ttk.Frame(frame)
        buttons.pack(anchor='w', pady=10)
        save = ttk.Button(buttons, text='Save', command=self.save_settings)
        save.pack(side='left', padx=(0, 8))
        self.edit_widgets.append(save)
        ttk.Button(buttons, text='Quit settings', command=lambda: self.show('Timer')).pack(side='left')
        self.label(frame, 'Quit settings returns to Timer without saving your edits.')
        ttk.Label(frame, textvariable=self.settings_message, wraplength=670).pack(anchor='w', pady=10)

    def build_history(self):
        frame = self.frames['History']
        self.label(frame, 'Completed study sessions, newest first. Breaks are not recorded.')
        self.history_message = self.label(frame, '')
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill='both', expand=True, pady=10)
        self.history = ttk.Treeview(table_frame, columns=('date', 'time', 'duration'), show='headings')
        for name, title in [('date', 'Date'), ('time', 'Time'), ('duration', 'Study minutes')]:
            self.history.heading(name, text=title)
            self.history.column(name, width=180, anchor='center')
        scrollbar = ttk.Scrollbar(table_frame, orient='vertical', command=self.history.yview)
        self.history.configure(yscrollcommand=scrollbar.set)
        self.history.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

    def build_help(self):
        frame = self.frames['Help']
        self.label(frame, 'How to use the app')
        steps = [
            '1. Open Settings to change the times, then click Save.',
            '2. Open Timer and click Start study.',
            '3. Use Pause and Resume if needed.',
            '4. When study ends, the session is saved and the break starts automatically.',
            '5. After the break ends, click Start study when ready.',
            '6. Open History to see completed study sessions.'
        ]
        for step in steps:
            self.label(frame, step)
        self.label(frame, 'You can browse these screens while the timer continues. A paused timer stays paused.')
        ttk.Button(frame, text='Back', command=lambda: self.show(self.previous_screen)).pack(anchor='w', pady=15)

    def show(self, name):
        if name == 'Help' and self.screen != 'Help':
            self.previous_screen = self.screen
        for frame in self.frames.values():
            frame.pack_forget()
        self.screen = name
        self.frames[name].pack(fill='both', expand=True)
        for title, button in self.nav_buttons.items():
            button.configure(text=f'[{title}]' if title == name else title)
        if name == 'Settings':
            self.study_input.set(str(self.data.study_minutes))
            self.break_input.set(str(self.data.break_minutes))
            self.settings_message.set('')
            self.lock_settings()
        if name == 'History':
            self.refresh_history()
        self.refresh_timer()

    def lock_settings(self):
        locked = self.timer.active
        for widget in self.edit_widgets:
            widget.configure(state='disabled' if locked else 'normal')
        if locked:
            self.settings_message.set('A timer is active or paused. Finish it before changing times.')

    def preset(self, study, rest):
        if not self.timer.active:
            self.study_input.set(str(study))
            self.break_input.set(str(rest))
            self.settings_message.set('Preset selected. Click Save to apply it.')

    def save_settings(self):
        if self.timer.active:
            return
        try:
            study_text = self.study_input.get().strip()
            break_text = self.break_input.get().strip()
            if not study_text.isascii() or not study_text.isdigit() or not break_text.isascii() or not break_text.isdigit():
                raise ValueError('Use whole numbers: study 1–120 minutes, break 1–60 minutes.')
            self.data.save_settings(int(study_text), int(break_text))
        except ValueError as error:
            self.settings_message.set(str(error) + ' Previous settings were kept.')
            return
        except OSError:
            self.settings_message.set('Could not save settings. Check folder permissions and try again.')
            return
        self.settings_message.set(f'Saved: study {self.data.study_minutes} minutes, break {self.data.break_minutes} minutes.')
        self.refresh_timer()

    def timer_action(self):
        self.advance_timer()
        if not self.timer.active:
            if self.pending_session:
                self.message.set('Retry saving the previous session before starting another.')
                return
            self.session_minutes = self.data.study_minutes
            self.timer.start('study', self.session_minutes * 60)
            self.message.set('Study started. You can pause at any time.')
        elif self.timer.paused:
            self.timer.resume()
            self.message.set('Timer resumed.')
        else:
            self.timer.pause()
            self.message.set('Timer paused. Click Resume to continue.')
        self.lock_settings()
        self.refresh_timer()

    def retry_save(self):
        if self.pending_session:
            try:
                self.data.save_session(self.pending_session)
            except OSError:
                self.message.set('Could not save history. Check folder permissions, then retry.')
                self.retry.pack(pady=5)
                return False
            self.pending_session = None
            self.retry.pack_forget()
            self.refresh_history()
            self.message.set('Study session saved to history.')
        return True

    def advance_timer(self):
        if not self.timer.active or self.timer.paused or self.timer.seconds_left() > 0:
            return
        if self.timer.phase == 'study':
            self.pending_session = {'completed_at': datetime.now().isoformat(timespec='seconds'),
                                    'duration_minutes': self.session_minutes}
            saved = self.retry_save()
            self.timer.start('break', self.data.break_minutes * 60)
            if saved:
                self.message.set('Study finished. Saved to history. Break started.')
            else:
                self.message.set('Study finished. Break started. History could not be saved; please retry.')
        else:
            self.timer.finish()
            self.message.set('Break finished. Ready to study again.' if not self.pending_session else
                             'Break finished. Retry saving the study session before starting again.')
            self.settings_message.set('Timer finished. You can now change the times.')
        self.lock_settings()

    def refresh_timer(self):
        active = self.timer.active
        seconds = self.timer.seconds_left() if active else self.data.study_minutes * 60
        self.time_text.set(f'{seconds // 60:02d}:{seconds % 60:02d}')
        phase = self.timer.phase.capitalize() if active else 'Ready to study'
        self.phase_text.set(phase + (' — paused' if self.timer.paused else ''))
        self.action.configure(text=('Resume' if self.timer.paused else 'Pause') if active else 'Start study')
        self.duration_label.configure(text=f'Study: {self.data.study_minutes} minutes | Break: {self.data.break_minutes} minutes')

    def refresh_history(self):
        self.history.delete(*self.history.get_children())
        for entry in reversed(self.data.sessions):
            stamp = entry['completed_at'].replace('T', ' ').split(' ', 1)
            self.history.insert('', 'end', values=(stamp[0], stamp[1] if len(stamp) > 1 else '', entry['duration_minutes']))
        self.history_message.configure(text='No study sessions yet.' if not self.data.sessions else
                                       f'{len(self.data.sessions)} completed study session(s).')

    def tick(self):
        self.advance_timer()
        self.refresh_timer()
        self.root.after(100, self.tick)

    def close(self):
        if self.timer.active or self.pending_session:
            warning = 'An unfinished timer will end. Completed, saved history will be kept. Close the app?'
            if self.pending_session:
                warning = 'A completed session has not been saved. Closing will lose it. Close anyway?'
            if not messagebox.askyesno('Close app?', warning, parent=self.root):
                return
        self.root.destroy()


def main():
    root = tk.Tk()
    try:
        PomodoroApp(root)
    except (OSError, ValueError, KeyError, TypeError) as error:
        messagebox.showerror('Cannot load saved data',
                             f'The saved data could not be read. It has not been overwritten.\n{error}', parent=root)
        root.destroy()
        return
    root.mainloop()


if __name__ == '__main__':
    main()
