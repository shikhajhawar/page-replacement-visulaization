from tkinter import BOTH, LEFT, Button, Frame, Label, Toplevel

from .theme import THEME


class AlertPopup:
    @staticmethod
    def show(parent, title, message):
        popup = Toplevel(parent)
        popup.title("SYSTEM ALERT")
        popup.configure(bg=THEME["dark"])
        popup.transient(parent)
        popup.grab_set()
        popup.resizable(False, False)

        outer = Frame(popup, bg=THEME["red"], padx=2, pady=2)
        outer.pack(fill=BOTH, expand=True, padx=16, pady=16)
        body = Frame(outer, bg=THEME["panel"], padx=18, pady=16)
        body.pack(fill=BOTH, expand=True)

        top = Frame(body, bg=THEME["panel"])
        top.pack(fill=BOTH)
        Label(top, text="!", bg=THEME["red"], fg="#ffffff", width=3, font=("Consolas", 20, "bold")).pack(side=LEFT, padx=(0, 12))
        Label(top, text="SYSTEM ALERT", bg=THEME["panel"], fg=THEME["red"], font=("Consolas", 18, "bold")).pack(side=LEFT, anchor="n")

        Label(body, text=title.upper(), bg=THEME["panel"], fg=THEME["amber"], font=("Consolas", 11, "bold")).pack(anchor="w", pady=(14, 0))
        Label(body, text=message.upper(), bg=THEME["panel"], fg=THEME["text"], justify=LEFT, wraplength=460, font=("Consolas", 10)).pack(anchor="w", pady=14)
        Button(
            body,
            text="ACKNOWLEDGE",
            command=popup.destroy,
            bg=THEME["red"],
            fg="#ffffff",
            activebackground=THEME["amber"],
            activeforeground=THEME["dark"],
            bd=0,
            padx=22,
            pady=9,
            font=("Consolas", 10, "bold"),
        ).pack(anchor="e")

        popup.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (popup.winfo_width() // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (popup.winfo_height() // 2)
        popup.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        parent.wait_window(popup)
