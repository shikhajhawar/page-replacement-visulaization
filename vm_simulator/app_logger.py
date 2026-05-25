import time
from tkinter import END


class Logger:
    def __init__(self, widget=None):
        self.widget = widget

    def bind(self, widget):
        self.widget = widget

    def write(self, message, level="INFO"):
        if not self.widget:
            return
        timestamp = time.strftime("%H:%M:%S")
        self.widget.configure(state="normal")
        self.widget.insert(END, f"[{timestamp}] [{level}] {message}\n", level)
        self.widget.see(END)
        self.widget.configure(state="disabled")
