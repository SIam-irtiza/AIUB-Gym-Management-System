import json
import os
import tkinter as tk
from tkinter import messagebox, ttk

from utils import BASE_DIR


TRAINERS_FILE = os.path.join(BASE_DIR, "data", "trainers.json")
SPECIALTIES = ("Strength Training", "Cardio", "Weight Loss", "Yoga", "CrossFit", "Nutrition")
STATUSES = ("Active", "Inactive")


def load_trainers():
    if not os.path.exists(TRAINERS_FILE):
        os.makedirs(os.path.dirname(TRAINERS_FILE), exist_ok=True)
        with open(TRAINERS_FILE, "w", encoding="utf-8") as file:
            json.dump([], file)
    with open(TRAINERS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_trainers(trainers):
    with open(TRAINERS_FILE, "w", encoding="utf-8") as file:
        json.dump(trainers, file, indent=4)


def next_trainer_id(trainers):
    numbers = []
    for trainer in trainers:
        try:
            numbers.append(int(str(trainer.get("trainer_id", ""))[2:]))
        except ValueError:
            continue
    return f"TR{max(numbers, default=0) + 1:04d}"


def open_trainers():
    window = tk.Toplevel()
    window.title("AIUB GYM | Trainers")
    window.geometry("1180x760")
    window.configure(bg="#F4F7FB")

    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure("Trainers.Treeview", rowheight=36, font=("Segoe UI", 10), background="white",
                    fieldbackground="white", foreground="#314B6B", borderwidth=0)
    style.map("Trainers.Treeview", background=[("selected", "#DCEBFC")], foreground=[("selected", "#17365F")])
    style.configure("Trainers.Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#EAF1F8",
                    foreground="#38536E", relief="flat", padding=(10, 10))
    style.configure("Trainers.TCombobox", padding=7, font=("Segoe UI", 10))

    header = tk.Frame(window, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"),
             bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="Trainer Management", font=("Segoe UI", 23, "bold"),
             bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)

    workspace = tk.Frame(window, bg="#F4F7FB")
    workspace.pack(fill="both", expand=True, padx=28, pady=20)
    form = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    form.pack(fill="x")
    tk.Label(form, text="Add trainer", font=("Segoe UI", 14, "bold"), bg="white", fg="#17365F").grid(
        row=0, column=0, columnspan=6, sticky="w", padx=20, pady=(15, 2))
    tk.Label(form, text="Add a gym trainer and manage their availability from one place.", font=("Segoe UI", 9),
             bg="white", fg="#75859A").grid(row=1, column=0, columnspan=6, sticky="w", padx=20, pady=(0, 11))

    name_var, phone_var, email_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    specialty_var, status_var = tk.StringVar(value=SPECIALTIES[0]), tk.StringVar(value="Active")

    def label(row, column, text):
        tk.Label(form, text=text, font=("Segoe UI", 9, "bold"), bg="white", fg="#39546F").grid(
            row=row, column=column, padx=(20 if column == 0 else 10, 8), pady=(0, 4), sticky="w")

    def entry(var, row, column, width=24):
        widget = tk.Entry(form, textvariable=var, width=width, font=("Segoe UI", 10), relief="solid", bd=1)
        widget.grid(row=row, column=column, columnspan=2, padx=(20 if column == 0 else 10, 10), pady=(0, 12), ipady=7, sticky="w")
        return widget

    label(2, 0, "Trainer name *")
    label(2, 2, "Phone number *")
    label(2, 4, "Email")
    name_entry = entry(name_var, 3, 0)
    entry(phone_var, 3, 2)
    entry(email_var, 3, 4)
    label(4, 0, "Specialty")
    label(4, 2, "Status")
    ttk.Combobox(form, textvariable=specialty_var, values=SPECIALTIES, state="readonly", style="Trainers.TCombobox", width=21).grid(
        row=5, column=0, columnspan=2, padx=(20, 10), pady=(0, 15), sticky="w")
    ttk.Combobox(form, textvariable=status_var, values=STATUSES, state="readonly", style="Trainers.TCombobox", width=20).grid(
        row=5, column=2, columnspan=2, padx=(10, 10), pady=(0, 15), sticky="w")

    columns = ("Trainer ID", "Name", "Phone", "Email", "Specialty", "Status")
    table_title = tk.Frame(workspace, bg="#F4F7FB")
    table_title.pack(fill="x", pady=(19, 9))
    tk.Label(table_title, text="Trainer directory", font=("Segoe UI", 14, "bold"), bg="#F4F7FB", fg="#17365F").pack(side="left")
    total_label = tk.Label(table_title, text="0 trainers", font=("Segoe UI", 9, "bold"), bg="#E5F1FF", fg="#0B4EA2", padx=10, pady=5)
    total_label.pack(side="right")
    table_card = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    table_card.pack(fill="both", expand=True)
    table_frame = tk.Frame(table_card, bg="white")
    table_frame.pack(fill="both", expand=True, padx=16, pady=14)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
    scrollbar.pack(side="right", fill="y")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Trainers.Treeview", height=9,
                        yscrollcommand=scrollbar.set)
    scrollbar.config(command=tree.yview)
    widths = {"Trainer ID": 105, "Name": 190, "Phone": 135, "Email": 240, "Specialty": 180, "Status": 100}
    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=widths[column], anchor="w" if column in ("Name", "Email", "Specialty") else "center")
    tree.pack(fill="both", expand=True)

    def get_trainers():
        try:
            return load_trainers()
        except (OSError, ValueError):
            messagebox.showerror("Error", "Trainer data could not be loaded.", parent=window)
            return []

    def populate(trainers):
        for item in tree.get_children():
            tree.delete(item)
        for trainer in trainers:
            tree.insert("", "end", values=tuple(trainer.get(key, "") for key in (
                "trainer_id", "name", "phone", "email", "specialty", "status")))
        total_label.config(text=f"{len(trainers)} trainer{'s' if len(trainers) != 1 else ''}")

    def refresh():
        search_var.set("")
        populate(get_trainers())

    def clear_form():
        name_var.set(""); phone_var.set(""); email_var.set("")
        specialty_var.set(SPECIALTIES[0]); status_var.set("Active")
        name_entry.focus_set()

    def add_trainer():
        name, phone, email = name_var.get().strip(), phone_var.get().strip(), email_var.get().strip()
        if not name or not phone:
            messagebox.showerror("Required fields", "Trainer name and phone number are required.", parent=window)
            return
        if not phone.isdigit() or len(phone) != 11:
            messagebox.showerror("Invalid phone", "Phone number must contain 11 digits.", parent=window)
            return
        trainers = get_trainers()
        if any(trainer.get("phone") == phone for trainer in trainers):
            messagebox.showerror("Duplicate trainer", "This phone number is already registered.", parent=window)
            return
        trainers.append({"trainer_id": next_trainer_id(trainers), "name": name, "phone": phone, "email": email,
                         "specialty": specialty_var.get(), "status": status_var.get()})
        try:
            save_trainers(trainers)
        except OSError:
            messagebox.showerror("Error", "Trainer could not be saved.", parent=window)
            return
        clear_form(); refresh()
        messagebox.showinfo("Success", "Trainer added successfully.", parent=window)

    def selected_trainer():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select trainer", "Select a trainer first.", parent=window)
            return None
        trainer_id = tree.item(selected, "values")[0]
        return next((trainer for trainer in get_trainers() if trainer.get("trainer_id") == trainer_id), None)

    def edit_trainer():
        trainer = selected_trainer()
        if not trainer:
            return
        edit = tk.Toplevel(window)
        edit.title("Edit Trainer")
        edit.geometry("480x450")
        edit.configure(bg="#F4F7FB")
        tk.Label(edit, text="Edit trainer", font=("Segoe UI", 18, "bold"), bg="#F4F7FB", fg="#17365F").pack(anchor="w", padx=24, pady=(20, 10))
        card = tk.Frame(edit, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 22))
        values = {key: tk.StringVar(value=trainer.get(key, "")) for key in ("name", "phone", "email", "specialty", "status")}
        for row, (label_text, key) in enumerate((("Name", "name"), ("Phone", "phone"), ("Email", "email"))):
            tk.Label(card, text=label_text, bg="white", font=("Segoe UI", 10, "bold")).grid(row=row, column=0, padx=20, pady=12, sticky="w")
            tk.Entry(card, textvariable=values[key], width=31).grid(row=row, column=1, padx=20, pady=12)
        for row, (label_text, key, options) in enumerate((("Specialty", "specialty", SPECIALTIES), ("Status", "status", STATUSES)), start=3):
            tk.Label(card, text=label_text, bg="white", font=("Segoe UI", 10, "bold")).grid(row=row, column=0, padx=20, pady=12, sticky="w")
            ttk.Combobox(card, textvariable=values[key], values=options, state="readonly", width=28).grid(row=row, column=1, padx=20, pady=12)

        def update():
            name, phone = values["name"].get().strip(), values["phone"].get().strip()
            if not name or not phone.isdigit() or len(phone) != 11:
                messagebox.showerror("Invalid values", "Provide a name and an 11-digit phone number.", parent=edit)
                return
            trainers = get_trainers()
            if any(item.get("phone") == phone and item.get("trainer_id") != trainer.get("trainer_id") for item in trainers):
                messagebox.showerror("Duplicate trainer", "This phone number is already registered.", parent=edit)
                return
            for item in trainers:
                if item.get("trainer_id") == trainer.get("trainer_id"):
                    item.update({key: values[key].get().strip() for key in values})
                    break
            save_trainers(trainers)
            edit.destroy(); refresh()

        tk.Button(card, text="Update trainer", command=update, cursor="hand2", relief="flat", bg="#0B4EA2", fg="white",
                  font=("Segoe UI", 10, "bold"), padx=15, pady=8).grid(row=5, column=0, columnspan=2, pady=18)

    def delete_trainer():
        trainer = selected_trainer()
        if not trainer:
            return
        if not messagebox.askyesno("Delete trainer", f"Delete {trainer.get('name', 'this trainer')}?", parent=window):
            return
        try:
            save_trainers([item for item in get_trainers() if item.get("trainer_id") != trainer.get("trainer_id")])
        except OSError:
            messagebox.showerror("Error", "Trainer could not be deleted.", parent=window)
            return
        refresh()

    def search():
        keyword = search_var.get().strip().lower()
        trainers = get_trainers()
        if keyword:
            trainers = [trainer for trainer in trainers if keyword in " ".join(str(trainer.get(key, "")) for key in ("trainer_id", "name", "phone", "email", "specialty", "status")).lower()]
        populate(trainers)

    tk.Button(form, text="Add trainer", command=add_trainer, cursor="hand2", relief="flat", bg="#0B4EA2", fg="white",
              activebackground="#083A7B", activeforeground="white", font=("Segoe UI", 10, "bold"), padx=16, pady=9).grid(
        row=5, column=4, columnspan=2, padx=(10, 20), pady=(0, 15), sticky="e")

    actions = tk.Frame(workspace, bg="#F4F7FB")
    actions.pack(fill="x", pady=(12, 0))
    search_var = tk.StringVar()
    search_entry = tk.Entry(actions, textvariable=search_var, width=28, font=("Segoe UI", 10), relief="solid", bd=1)
    search_entry.pack(side="left", ipady=6)
    search_entry.bind("<Return>", lambda event: search())

    def action_button(text, command, background="#E6EFF9", foreground="#28557F"):
        return tk.Button(actions, text=text, command=command, cursor="hand2", relief="flat", bg=background, fg=foreground,
                         activebackground=background, activeforeground=foreground, font=("Segoe UI", 9, "bold"), padx=11, pady=8)

    action_button("Search", search, "#0B4EA2", "white").pack(side="left", padx=7)
    action_button("Refresh", refresh).pack(side="left")
    action_button("Edit", edit_trainer).pack(side="left", padx=(20, 6))
    action_button("Delete", delete_trainer, "#FCE8E8", "#B64040").pack(side="left")
    refresh()
    name_entry.focus_set()
