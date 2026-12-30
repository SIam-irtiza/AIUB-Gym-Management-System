import tkinter as tk
from tkinter import ttk
from config import *

class SplashScreen:

    def __init__(self, root):

        self.root = root

        self.root.title(APP_TITLE)
        self.root.geometry("700x400")
        self.root.configure(bg="white")
        self.root.overrideredirect(True)

        width = 700
        height = 400

        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()

        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)

        root.geometry(f"{width}x{height}+{x}+{y}")

        try:
            self.logo = tk.PhotoImage(file=LOGO_PATH)
            max_logo_width = 220
            max_logo_height = 130
            scale = max(
                1,
                -(-self.logo.width() // max_logo_width),
                -(-self.logo.height() // max_logo_height)
            )
            if scale > 1:
                self.logo = self.logo.subsample(scale, scale)
            tk.Label(root, image=self.logo, bg="white").pack(pady=20)
        except tk.TclError:
            pass

        tk.Label(
            root,
            text="AIUB GYM\nMANAGEMENT SYSTEM",
            font=TITLE_FONT,
            bg="white",
            fg=PRIMARY_COLOR
        ).pack()

        tk.Label(
            root,
            text=VERSION,
            bg="white",
            font=NORMAL_FONT
        ).pack(pady=5)

        self.progress = ttk.Progressbar(
            root,
            orient="horizontal",
            length=400,
            mode="determinate"
        )

        self.progress.pack(pady=30)

        self.loading()

    def loading(self):

        if self.progress["value"] < 100:

            self.progress["value"] += 2

            self.root.after(50, self.loading)

        else:

            self.root.destroy()

            from login import open_login
            open_login()
