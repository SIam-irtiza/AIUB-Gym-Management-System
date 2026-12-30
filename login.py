import tkinter as tk
from tkinter import messagebox
from config import *
from register import open_register

root = None
username_entry = None
password_entry = None
show_var = None


def login():
    username = username_entry.get()
    password = password_entry.get()

    if username == "admin" and password == "admin123":

        root.destroy()

        from dashboard import open_dashboard
        open_dashboard()

    else:
        messagebox.showerror("Error", "Invalid Username or Password")


def show_password():
    if show_var.get():
        password_entry.config(show="")
    else:
        password_entry.config(show="*")


def open_login():

    global root, username_entry, password_entry, show_var

    root = tk.Tk()

    root.title(APP_TITLE)
    root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    root.configure(bg="#EAF2FF")
    root.resizable(False, False)

    tk.Label(
        root,
        text="AIUB GYM MANAGEMENT SYSTEM",
        font=("Segoe UI", 28, "bold"),
        fg="#0B4EA2",
        bg="#EAF2FF"
    ).pack(pady=40)

    frame = tk.Frame(
        root,
        bg="white",
        bd=2,
        relief="ridge"
    )

    frame.place(
        relx=0.5,
        rely=0.5,
        anchor="center",
        width=450,
        height=420
    )

    tk.Label(
        frame,
        text="ADMIN LOGIN",
        font=("Segoe UI", 20, "bold"),
        bg="white",
        fg="#0B4EA2"
    ).pack(pady=20)

    tk.Label(
        frame,
        text="Username",
        bg="white",
        font=("Segoe UI", 11)
    ).pack(anchor="w", padx=40)

    username_entry = tk.Entry(
        frame,
        font=("Segoe UI", 12),
        width=30
    )
    username_entry.pack(pady=5)

    tk.Label(
        frame,
        text="Password",
        bg="white",
        font=("Segoe UI", 11)
    ).pack(anchor="w", padx=40)

    password_entry = tk.Entry(
        frame,
        show="*",
        font=("Segoe UI", 12),
        width=30
    )
    password_entry.pack(pady=5)

    show_var = tk.BooleanVar()

    tk.Checkbutton(
        frame,
        text="Show Password",
        variable=show_var,
        command=show_password,
        bg="white"
    ).pack(anchor="w", padx=35, pady=10)

    tk.Button(
        frame,
        text="LOGIN",
        bg="#0B4EA2",
        fg="white",
        font=("Segoe UI", 12, "bold"),
        width=20,
        command=login
    ).pack(pady=20)

    tk.Button(
        frame,
        text="REGISTER",
        font=("Segoe UI", 11),
        width=20,
        command=open_register
    ).pack()

    root.mainloop()
