import json
import os
import tkinter as tk
from tkinter import messagebox, ttk

from utils import BASE_DIR


EQUIPMENT_FILE = os.path.join(BASE_DIR, "data", "equipment.json")
CATEGORIES = ("Cardio", "Strength", "Free Weights", "Accessories", "Fitness Tools")
CONDITIONS = ("Excellent", "Good", "Needs Service", "Out of Service")


def load_equipment():
    if not os.path.exists(EQUIPMENT_FILE):
        os.makedirs(os.path.dirname(EQUIPMENT_FILE), exist_ok=True)
        with open(EQUIPMENT_FILE, "w", encoding="utf-8") as file:
            json.dump([], file)
    with open(EQUIPMENT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_equipment(items):
    with open(EQUIPMENT_FILE, "w", encoding="utf-8") as file:
        json.dump(items, file, indent=4)


def next_equipment_id(items):
    numbers = []
    for item in items:
        try:
            numbers.append(int(str(item.get("equipment_id", ""))[2:]))
        except ValueError:
            continue
    return f"EQ{max(numbers, default=0) + 1:04d}"


def open_equipment():
    window = tk.Toplevel()
    window.title("AIUB GYM | Equipment")
    window.geometry("1180x760")
    window.configure(bg="#F4F7FB")
    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure("Equipment.Treeview", rowheight=36, font=("Segoe UI", 10), background="white",
                    fieldbackground="white", foreground="#314B6B", borderwidth=0)
    style.map("Equipment.Treeview", background=[("selected", "#DCEBFC")], foreground=[("selected", "#17365F")])
    style.configure("Equipment.Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#EAF1F8",
                    foreground="#38536E", relief="flat", padding=(10, 10))
    style.configure("Equipment.TCombobox", padding=7, font=("Segoe UI", 10))

    header = tk.Frame(window, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"), bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="Equipment Inventory", font=("Segoe UI", 23, "bold"), bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)
    workspace = tk.Frame(window, bg="#F4F7FB")
    workspace.pack(fill="both", expand=True, padx=28, pady=20)

    form = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    form.pack(fill="x")
    tk.Label(form, text="Add equipment", font=("Segoe UI", 14, "bold"), bg="white", fg="#17365F").grid(row=0, column=0, columnspan=6, sticky="w", padx=20, pady=(15, 2))
    tk.Label(form, text="Track available equipment, quantity, and maintenance condition.", font=("Segoe UI", 9), bg="white", fg="#75859A").grid(row=1, column=0, columnspan=6, sticky="w", padx=20, pady=(0, 11))
    name_var, quantity_var = tk.StringVar(), tk.StringVar(value="1")
    category_var, condition_var = tk.StringVar(value=CATEGORIES[0]), tk.StringVar(value="Excellent")

    def label(row, column, text):
        tk.Label(form, text=text, font=("Segoe UI", 9, "bold"), bg="white", fg="#39546F").grid(row=row, column=column, padx=(20 if column == 0 else 10, 8), pady=(0, 4), sticky="w")

    def entry(variable, row, column, width=23):
        control = tk.Entry(form, textvariable=variable, width=width, font=("Segoe UI", 10), relief="solid", bd=1)
        control.grid(row=row, column=column, columnspan=2, padx=(20 if column == 0 else 10, 10), pady=(0, 14), ipady=7, sticky="w")
        return control

    label(2, 0, "Equipment name *"); label(2, 2, "Category"); label(2, 4, "Quantity *")
    name_entry = entry(name_var, 3, 0)
    ttk.Combobox(form, textvariable=category_var, values=CATEGORIES, state="readonly", style="Equipment.TCombobox", width=21).grid(row=3, column=2, columnspan=2, padx=(10, 10), pady=(0, 14), sticky="w")
    entry(quantity_var, 3, 4, 18)
    label(4, 0, "Condition")
    ttk.Combobox(form, textvariable=condition_var, values=CONDITIONS, state="readonly", style="Equipment.TCombobox", width=21).grid(row=5, column=0, columnspan=2, padx=(20, 10), pady=(0, 15), sticky="w")

    columns = ("Equipment ID", "Equipment Name", "Category", "Quantity", "Condition")
    table_title = tk.Frame(workspace, bg="#F4F7FB")
    table_title.pack(fill="x", pady=(19, 9))
    tk.Label(table_title, text="Equipment directory", font=("Segoe UI", 14, "bold"), bg="#F4F7FB", fg="#17365F").pack(side="left")
    total_label = tk.Label(table_title, text="0 items", font=("Segoe UI", 9, "bold"), bg="#E5F1FF", fg="#0B4EA2", padx=10, pady=5)
    total_label.pack(side="right")
    table_card = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    table_card.pack(fill="both", expand=True)
    table_frame = tk.Frame(table_card, bg="white")
    table_frame.pack(fill="both", expand=True, padx=16, pady=14)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
    scrollbar.pack(side="right", fill="y")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Equipment.Treeview", height=9, yscrollcommand=scrollbar.set)
    scrollbar.config(command=tree.yview)
    for column, width in zip(columns, (125, 310, 185, 130, 180)):
        tree.heading(column, text=column)
        tree.column(column, width=width, anchor="w" if column in ("Equipment Name", "Category") else "center")
    tree.pack(fill="both", expand=True)

    def get_items():
        try:
            return load_equipment()
        except (OSError, ValueError):
            messagebox.showerror("Error", "Equipment data could not be loaded.", parent=window)
            return []

    def populate(items):
        for row in tree.get_children(): tree.delete(row)
        for item in items:
            tree.insert("", "end", values=tuple(item.get(key, "") for key in ("equipment_id", "name", "category", "quantity", "condition")))
        total_label.config(text=f"{len(items)} item{'s' if len(items) != 1 else ''}")

    def refresh():
        search_var.set(""); populate(get_items())

    def add_item():
        name = name_var.get().strip()
        try: quantity = int(quantity_var.get().strip())
        except ValueError: quantity = 0
        if not name or quantity < 1:
            messagebox.showerror("Invalid details", "Enter an equipment name and a quantity of at least 1.", parent=window); return
        items = get_items()
        items.append({"equipment_id": next_equipment_id(items), "name": name, "category": category_var.get(), "quantity": quantity, "condition": condition_var.get()})
        try: save_equipment(items)
        except OSError:
            messagebox.showerror("Error", "Equipment could not be saved.", parent=window); return
        name_var.set(""); quantity_var.set("1"); category_var.set(CATEGORIES[0]); condition_var.set("Excellent")
        refresh(); name_entry.focus_set()

    def selected_item():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select equipment", "Select an equipment item first.", parent=window); return None
        equipment_id = tree.item(selected, "values")[0]
        return next((item for item in get_items() if item.get("equipment_id") == equipment_id), None)

    def edit_item():
        item = selected_item()
        if not item: return
        edit = tk.Toplevel(window); edit.title("Edit Equipment"); edit.geometry("470x430"); edit.configure(bg="#F4F7FB")
        tk.Label(edit, text="Edit equipment", font=("Segoe UI", 18, "bold"), bg="#F4F7FB", fg="#17365F").pack(anchor="w", padx=24, pady=(20, 10))
        card = tk.Frame(edit, bg="white", highlightbackground="#DCE6F1", highlightthickness=1); card.pack(fill="both", expand=True, padx=24, pady=(0, 22))
        values = {key: tk.StringVar(value=str(item.get(key, ""))) for key in ("name", "category", "quantity", "condition")}
        for row, (text, key) in enumerate((("Name", "name"), ("Quantity", "quantity"))):
            tk.Label(card, text=text, bg="white", font=("Segoe UI", 10, "bold")).grid(row=row, column=0, padx=20, pady=12, sticky="w")
            tk.Entry(card, textvariable=values[key], width=28).grid(row=row, column=1, padx=20, pady=12)
        for row, (text, key, options) in enumerate((("Category", "category", CATEGORIES), ("Condition", "condition", CONDITIONS)), start=2):
            tk.Label(card, text=text, bg="white", font=("Segoe UI", 10, "bold")).grid(row=row, column=0, padx=20, pady=12, sticky="w")
            ttk.Combobox(card, textvariable=values[key], values=options, state="readonly", width=25).grid(row=row, column=1, padx=20, pady=12)
        def update():
            try: quantity = int(values["quantity"].get().strip())
            except ValueError: quantity = 0
            if not values["name"].get().strip() or quantity < 1:
                messagebox.showerror("Invalid details", "Provide a name and a quantity of at least 1.", parent=edit); return
            items = get_items()
            for record in items:
                if record.get("equipment_id") == item.get("equipment_id"):
                    record.update({"name": values["name"].get().strip(), "category": values["category"].get(), "quantity": quantity, "condition": values["condition"].get()})
                    break
            save_equipment(items); edit.destroy(); refresh()
        tk.Button(card, text="Update equipment", command=update, cursor="hand2", relief="flat", bg="#0B4EA2", fg="white", font=("Segoe UI", 10, "bold"), padx=15, pady=8).grid(row=4, column=0, columnspan=2, pady=17)

    def delete_item():
        item = selected_item()
        if not item: return
        if not messagebox.askyesno("Delete equipment", f"Delete {item.get('name', 'this item')}?", parent=window): return
        try: save_equipment([record for record in get_items() if record.get("equipment_id") != item.get("equipment_id")])
        except OSError:
            messagebox.showerror("Error", "Equipment could not be deleted.", parent=window); return
        refresh()

    def search():
        keyword = search_var.get().strip().lower(); items = get_items()
        if keyword: items = [item for item in items if keyword in " ".join(str(item.get(key, "")) for key in ("equipment_id", "name", "category", "condition")).lower()]
        populate(items)

    tk.Button(form, text="Add equipment", command=add_item, cursor="hand2", relief="flat", bg="#0B4EA2", fg="white", activebackground="#083A7B", activeforeground="white", font=("Segoe UI", 10, "bold"), padx=16, pady=9).grid(row=5, column=4, columnspan=2, padx=(10, 20), pady=(0, 15), sticky="e")
    actions = tk.Frame(workspace, bg="#F4F7FB"); actions.pack(fill="x", pady=(12, 0))
    search_var = tk.StringVar()
    search_entry = tk.Entry(actions, textvariable=search_var, width=28, font=("Segoe UI", 10), relief="solid", bd=1); search_entry.pack(side="left", ipady=6); search_entry.bind("<Return>", lambda event: search())
    def action(text, command, bg="#E6EFF9", fg="#28557F"):
        return tk.Button(actions, text=text, command=command, cursor="hand2", relief="flat", bg=bg, fg=fg, activebackground=bg, activeforeground=fg, font=("Segoe UI", 9, "bold"), padx=11, pady=8)
    action("Search", search, "#0B4EA2", "white").pack(side="left", padx=7)
    action("Refresh", refresh).pack(side="left")
    action("Edit", edit_item).pack(side="left", padx=(20, 6))
    action("Delete", delete_item, "#FCE8E8", "#B64040").pack(side="left")
    refresh(); name_entry.focus_set()
