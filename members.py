import csv
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageOps, ImageTk

from utils import load_members, save_members
from validation import validate_aiub_id, validate_email, validate_phone


tree = None
search_var = None
total_label = None

COLUMNS = ("Member ID", "AIUB ID", "Name", "Category", "Department", "Phone", "Slot")
FIELDS = ("member_id", "aiub_id", "name", "category", "department", "phone", "slot")


def member_values(member):
    return tuple(member.get(field, "") for field in FIELDS)


def populate_table(members, label=None):
    for item in tree.get_children():
        tree.delete(item)
    for member in members:
        tree.insert("", "end", values=member_values(member))
    total_label.config(text=label or f"Total Members : {len(members)}")


def load_table():
    try:
        populate_table(load_members())
    except (OSError, ValueError):
        messagebox.showerror("Error", "Member data could not be loaded.")


def search_member():
    keyword = search_var.get().strip().lower()
    if not keyword:
        load_table()
        return
    try:
        members = load_members()
    except (OSError, ValueError):
        messagebox.showerror("Error", "Member data could not be loaded.")
        return
    matches = [
        member for member in members
        if any(keyword in str(member.get(field, "")).lower()
               for field in ("member_id", "aiub_id", "name", "department"))
    ]
    populate_table(matches, f"Search Result : {len(matches)}")


def view_member():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Warning", "Select a member first.")
        return
    member_id = tree.item(selected, "values")[0]
    try:
        member = next(member for member in load_members()
                      if member.get("member_id") == member_id)
    except (OSError, ValueError, StopIteration):
        messagebox.showerror("Error", "Member details could not be loaded.")
        return
    open_profile(member)


def open_profile(member):
    profile = tk.Toplevel()
    profile.title("AIUB GYM | Member Profile")
    profile.geometry("760x590")
    profile.configure(bg="#F4F7FB")
    profile.transient()

    header = tk.Frame(profile, bg="#0B4EA2", height=90)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="MEMBER PROFILE", font=("Segoe UI", 10, "bold"),
             bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=28, pady=(16, 0))
    tk.Label(header, text=member.get("name", "Member"), font=("Segoe UI", 21, "bold"),
             bg="#0B4EA2", fg="white").pack(anchor="w", padx=28)

    content = tk.Frame(profile, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    content.pack(fill="both", expand=True, padx=25, pady=20)

    photo_panel = tk.Frame(content, bg="#EDF4FC", width=220)
    photo_panel.pack(side="left", fill="y")
    photo_panel.pack_propagate(False)
    tk.Label(photo_panel, text="MEMBER PHOTO", font=("Segoe UI", 9, "bold"),
             bg="#EDF4FC", fg="#52708F").pack(pady=(28, 12))

    photo_file = member.get("photo", "")
    image_label = tk.Label(photo_panel, bg="#D9E5F1", fg="#617992", font=("Segoe UI", 10),
                           width=20, height=10, text="No photo\navailable")
    image_label.pack(padx=25)
    if photo_file and os.path.isfile(photo_file):
        try:
            with Image.open(photo_file) as source:
                photo = ImageTk.PhotoImage(ImageOps.fit(source.convert("RGB"), (160, 190), method=Image.Resampling.LANCZOS))
            image_label.config(image=photo, text="", width=160, height=190)
            image_label.image = photo
        except (OSError, ValueError):
            image_label.config(text="Photo could not\nbe loaded")
    tk.Label(photo_panel, text=member.get("member_id", ""), font=("Segoe UI", 11, "bold"),
             bg="#EDF4FC", fg="#0B4EA2").pack(pady=(16, 2))
    tk.Label(photo_panel, text=member.get("department", "Not provided"), font=("Segoe UI", 9),
             bg="#EDF4FC", fg="#617992").pack()

    details = tk.Frame(content, bg="white")
    details.pack(side="left", fill="both", expand=True, padx=25, pady=20)
    tk.Label(details, text="Profile details", font=("Segoe UI", 14, "bold"),
             bg="white", fg="#17365F").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 9))

    fields = (
        ("AIUB ID", "aiub_id"), ("Phone", "phone"), ("Email", "email"), ("Category", "category"),
        ("Department", "department"), ("Preferred Slot", "slot"),
        ("Height (cm)", "height"), ("Weight (kg)", "weight"), ("BMI", "bmi"),
    )
    for row, (label, key) in enumerate(fields, start=1):
        value = member.get(key, "Not provided") or "Not provided"
        tk.Label(details, text=str(value), font=("Segoe UI", 10), bg="white", fg="#243E5B",
                 anchor="w", wraplength=320).grid(row=row, column=1, padx=(18, 0), pady=7, sticky="w")
        tk.Label(details, text=f"{label}:", font=("Segoe UI", 10, "bold"),
                 bg="white", fg="#526B84", anchor="w").grid(row=row, column=0, pady=7, sticky="w")

    tk.Button(profile, text="Close profile", command=profile.destroy, cursor="hand2", relief="flat",
              bg="#0B4EA2", fg="white", activebackground="#083A7B", activeforeground="white",
              font=("Segoe UI", 10, "bold"), padx=16, pady=8).pack(pady=(0, 18))


def edit_member():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Warning", "Select a member first.")
        return

    member_id = tree.item(selected, "values")[0]
    try:
        members = load_members()
        member = next(member for member in members if member.get("member_id") == member_id)
    except (OSError, ValueError, StopIteration):
        messagebox.showerror("Error", "Member details could not be loaded.")
        return

    edit_window = tk.Toplevel()
    edit_window.title("Edit Member")
    edit_window.geometry("650x650")
    edit_window.configure(bg="#f2f6fc")
    edit_window.transient()

    tk.Label(edit_window, text="EDIT MEMBER", font=("Segoe UI", 20, "bold"),
             bg="#f2f6fc", fg="#0B4EA2").pack(pady=18)
    form = tk.Frame(edit_window, bg="white", bd=1, relief="solid")
    form.pack(fill="both", expand=True, padx=25, pady=(0, 20))

    entry_fields = (("AIUB ID", "aiub_id"), ("Full Name", "name"), ("Phone", "phone"),
                    ("Email", "email"), ("Height (cm)", "height"), ("Weight (kg)", "weight"))
    entries = {}
    for row, (label, key) in enumerate(entry_fields):
        tk.Label(form, text=label, font=("Segoe UI", 10), bg="white").grid(
            row=row, column=0, padx=20, pady=8, sticky="w"
        )
        entry = tk.Entry(form, width=36, font=("Segoe UI", 10))
        entry.insert(0, str(member.get(key, "")))
        entry.grid(row=row, column=1, padx=20, pady=8, sticky="w")
        entries[key] = entry

    combobox_data = (
        ("Category", "category", ["Student", "Faculty", "Official"]),
        ("Department", "department", ["CSE", "EEE", "COE", "BBA", "Architecture", "English", "Law"]),
        ("Preferred Slot", "slot", ["7:00 AM - 9:00 AM", "9:00 AM - 11:00 AM", "3:00 PM - 5:00 PM", "5:00 PM - 7:00 PM"]),
    )
    combo_boxes = {}
    for index, (label, key, values) in enumerate(combobox_data, start=len(entry_fields)):
        tk.Label(form, text=label, font=("Segoe UI", 10), bg="white").grid(
            row=index, column=0, padx=20, pady=8, sticky="w"
        )
        box = ttk.Combobox(form, values=values, width=33, state="readonly")
        box.set(member.get(key, ""))
        box.grid(row=index, column=1, padx=20, pady=8, sticky="w")
        combo_boxes[key] = box

    photo_path = [member.get("photo", "")]
    photo_name = tk.StringVar(value=os.path.basename(photo_path[0]) if photo_path[0] else "No photo selected")
    photo_row = len(entry_fields) + len(combobox_data)
    tk.Label(form, text="Photo", font=("Segoe UI", 10), bg="white").grid(
        row=photo_row, column=0, padx=20, pady=8, sticky="w"
    )

    def change_photo():
        filename = filedialog.askopenfilename(
            title="Select Member Photo", filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
        )
        if filename:
            photo_path[0] = filename
            photo_name.set(os.path.basename(filename))

    tk.Button(form, text="Change Photo", command=change_photo).grid(
        row=photo_row, column=1, padx=20, pady=8, sticky="w"
    )
    tk.Label(form, textvariable=photo_name, bg="white", fg="#0B4EA2").grid(
        row=photo_row + 1, column=1, padx=20, sticky="w"
    )

    def update_member():
        aiub_id = entries["aiub_id"].get().strip()
        name = entries["name"].get().strip()
        phone = entries["phone"].get().strip()
        email = entries["email"].get().strip()
        category = combo_boxes["category"].get()
        department = combo_boxes["department"].get()
        slot = combo_boxes["slot"].get()
        try:
            height = float(entries["height"].get().strip())
            weight = float(entries["weight"].get().strip())
        except ValueError:
            messagebox.showerror("Error", "Height and weight must be numeric.", parent=edit_window)
            return
        if not all((aiub_id, name, phone, email, category, department, slot)) or height <= 0 or weight <= 0:
            messagebox.showerror("Error", "Please provide valid values for every field.", parent=edit_window)
            return
        if not validate_aiub_id(aiub_id) or not validate_phone(phone) or not validate_email(email):
            messagebox.showerror("Error", "AIUB ID, phone, or email format is invalid.", parent=edit_window)
            return
        if any(other.get("aiub_id") == aiub_id and other.get("member_id") != member_id for other in members):
            messagebox.showerror("Error", "This AIUB ID is already registered.", parent=edit_window)
            return

        member.update({
            "aiub_id": aiub_id, "name": name, "phone": phone, "email": email,
            "category": category, "department": department, "slot": slot,
            "height": height, "weight": weight, "bmi": f"{weight / ((height / 100) ** 2):.2f}",
            "photo": photo_path[0],
        })
        try:
            save_members(members)
        except OSError:
            messagebox.showerror("Error", "Member data could not be saved.", parent=edit_window)
            return
        edit_window.destroy()
        load_table()
        messagebox.showinfo("Success", "Member updated successfully.")

    button_row = photo_row + 2
    tk.Button(form, text="Update Member", command=update_member, bg="#0B4EA2", fg="white",
              font=("Segoe UI", 10, "bold"), width=16).grid(row=button_row, column=0, pady=22)
    tk.Button(form, text="Cancel", command=edit_window.destroy, width=16).grid(
        row=button_row, column=1, pady=22, sticky="w"
    )


def delete_member():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Warning", "Select a member first.")
        return
    member_id = tree.item(selected, "values")[0]
    if not messagebox.askyesno("Delete", f"Delete member {member_id}?"):
        return
    try:
        members = load_members()
        save_members([member for member in members if member.get("member_id") != member_id])
    except (OSError, ValueError):
        messagebox.showerror("Error", "Member could not be deleted.")
        return
    load_table()
    messagebox.showinfo("Success", "Member deleted successfully.")


def export_csv():
    try:
        members = load_members()
    except (OSError, ValueError):
        messagebox.showerror("Error", "Member data could not be loaded.")
        return
    if not members:
        messagebox.showwarning("Warning", "No data available.")
        return
    filename = filedialog.asksaveasfilename(
        defaultextension=".csv", filetypes=[("CSV File", "*.csv")]
    )
    if not filename:
        return
    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(COLUMNS)
            writer.writerows(member_values(member) for member in members)
    except OSError:
        messagebox.showerror("Error", "CSV file could not be saved.")
        return
    messagebox.showinfo("Success", "CSV export successful.")


def sort_column(column, reverse):
    items = [(tree.set(item, column), item) for item in tree.get_children("")]
    items.sort(key=lambda item: item[0].lower(), reverse=reverse)
    for index, (_, item) in enumerate(items):
        tree.move(item, "", index)
    tree.heading(column, command=lambda: sort_column(column, not reverse))


def open_members():
    global tree, search_var, total_label

    win = tk.Toplevel()
    win.title("AIUB GYM | Members")
    win.geometry("1180x720")
    win.configure(bg="#F4F7FB")

    header = tk.Frame(win, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"),
             bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="Member Management", font=("Segoe UI", 23, "bold"),
             bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)

    workspace = tk.Frame(win, bg="#F4F7FB")
    workspace.pack(fill="both", expand=True, padx=28, pady=20)

    toolbar = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    toolbar.pack(fill="x")
    search_area = tk.Frame(toolbar, bg="white")
    search_area.pack(side="left", padx=18, pady=14)
    tk.Label(search_area, text="Find a member", bg="white", fg="#39546F",
             font=("Segoe UI", 10, "bold")).pack(anchor="w")
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_area, textvariable=search_var, width=34, font=("Segoe UI", 10),
                            relief="solid", bd=1, highlightthickness=1,
                            highlightbackground="#C9D7E6", highlightcolor="#0B4EA2")
    search_entry.pack(pady=(5, 0), ipady=6)
    search_entry.bind("<Return>", lambda event: search_member())

    def toolbar_button(parent, text, command, bg, fg="white"):
        return tk.Button(parent, text=text, command=command, cursor="hand2", relief="flat", bg=bg, fg=fg,
                         activebackground=bg, activeforeground=fg, font=("Segoe UI", 9, "bold"), padx=12, pady=8)

    search_buttons = tk.Frame(toolbar, bg="white")
    search_buttons.pack(side="left", padx=(0, 12), pady=(31, 0))
    toolbar_button(search_buttons, "Search", search_member, "#0B4EA2").pack(side="left")
    toolbar_button(search_buttons, "Refresh", load_table, "#E6EFF9", "#28557F").pack(side="left", padx=7)

    export_holder = tk.Frame(toolbar, bg="white")
    export_holder.pack(side="right", padx=18, pady=(31, 0))
    toolbar_button(export_holder, "Export CSV", export_csv, "#E6EFF9", "#28557F").pack()

    table_header = tk.Frame(workspace, bg="#F4F7FB")
    table_header.pack(fill="x", pady=(20, 9))
    tk.Label(table_header, text="Member directory", bg="#F4F7FB", fg="#17365F",
             font=("Segoe UI", 14, "bold")).pack(side="left")
    total_label = tk.Label(table_header, text="Total Members : 0", bg="#E5F1FF", fg="#0B4EA2",
                           font=("Segoe UI", 9, "bold"), padx=10, pady=5)
    total_label.pack(side="right")

    style = ttk.Style(win)
    style.theme_use("clam")
    style.configure("Members.Treeview", rowheight=38, font=("Segoe UI", 10),
                    background="white", fieldbackground="white", foreground="#314B6B", borderwidth=0)
    style.map("Members.Treeview", background=[("selected", "#DCEBFC")], foreground=[("selected", "#17365F")])
    style.configure("Members.Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#EAF1F8",
                    foreground="#38536E", relief="flat", padding=(10, 10))
    style.map("Members.Treeview.Heading", background=[("active", "#DDE9F5")])

    table_card = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    table_card.pack(fill="both", expand=True)
    action_bar = tk.Frame(table_card, bg="white")
    action_bar.pack(fill="x", padx=16, pady=14)
    tk.Label(action_bar, text="Select a row to view or update a member", bg="white", fg="#7A8A9D",
             font=("Segoe UI", 9)).pack(side="left")
    actions = tk.Frame(action_bar, bg="white")
    actions.pack(side="right")
    toolbar_button(actions, "View profile", view_member, "#168663").pack(side="left")
    toolbar_button(actions, "Edit", edit_member, "#D88720").pack(side="left", padx=7)
    toolbar_button(actions, "Delete", delete_member, "#D95555").pack(side="left")

    tk.Frame(table_card, height=1, bg="#E5ECF4").pack(fill="x")
    table_frame = tk.Frame(table_card, bg="white")
    table_frame.pack(fill="both", expand=True, padx=16, pady=(12, 16))
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
    scrollbar.pack(side="right", fill="y")
    x_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal")
    x_scrollbar.pack(side="bottom", fill="x")

    tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", style="Members.Treeview", height=12,
                        yscrollcommand=scrollbar.set, xscrollcommand=x_scrollbar.set)
    scrollbar.config(command=tree.yview)
    x_scrollbar.config(command=tree.xview)
    column_widths = {"Member ID": 105, "AIUB ID": 115, "Name": 205, "Category": 100,
                     "Department": 120, "Phone": 130, "Slot": 180}
    for column in COLUMNS:
        tree.heading(column, text=column, command=lambda col=column: sort_column(col, False))
        tree.column(column, width=column_widths[column], anchor="w" if column == "Name" else "center", minwidth=90)
    tree.pack(fill="both", expand=True)
    tree.bind("<Double-1>", lambda event: view_member())
    load_table()
    search_entry.focus_set()
