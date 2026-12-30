import tkinter as tk
from tkinter import messagebox, ttk

from utils import load_members, save_members
from settings import load_settings


SLOTS = (
    "7:00 AM - 9:00 AM",
    "9:00 AM - 11:00 AM",
    "3:00 PM - 5:00 PM",
    "5:00 PM - 7:00 PM",
)
SLOT_CAPACITY = 30


def open_gym_slots():
    slot_capacity = int(load_settings().get("slot_capacity", SLOT_CAPACITY))
    window = tk.Toplevel()
    window.title("AIUB GYM | Gym Slots")
    window.geometry("1160x740")
    window.configure(bg="#F4F7FB")

    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure("Slots.Treeview", rowheight=36, font=("Segoe UI", 10), background="white",
                    fieldbackground="white", foreground="#314B6B", borderwidth=0)
    style.map("Slots.Treeview", background=[("selected", "#DCEBFC")], foreground=[("selected", "#17365F")])
    style.configure("Slots.Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#EAF1F8",
                    foreground="#38536E", relief="flat", padding=(10, 10))
    style.configure("Slots.TCombobox", padding=7, font=("Segoe UI", 10))

    header = tk.Frame(window, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"),
             bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="Gym Slot Management", font=("Segoe UI", 23, "bold"),
             bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)

    workspace = tk.Frame(window, bg="#F4F7FB")
    workspace.pack(fill="both", expand=True, padx=28, pady=20)
    tk.Label(workspace, text="Slot availability", font=("Segoe UI", 14, "bold"),
             bg="#F4F7FB", fg="#17365F").pack(anchor="w")
    tk.Label(workspace, text=f"Each gym slot has a capacity of {slot_capacity} members.", font=("Segoe UI", 9),
             bg="#F4F7FB", fg="#73839A").pack(anchor="w", pady=(1, 11))

    cards = tk.Frame(workspace, bg="#F4F7FB")
    cards.pack(fill="x")
    for column in range(len(SLOTS)):
        cards.grid_columnconfigure(column, weight=1)
    card_labels = {}
    colors = ("#0B4EA2", "#168663", "#7A58D1", "#D88720")
    for index, slot in enumerate(SLOTS):
        card = tk.Frame(cards, bg="white", height=106, highlightbackground="#DCE6F1", highlightthickness=1)
        card.grid(row=0, column=index, padx=5, sticky="nsew")
        card.grid_propagate(False)
        tk.Frame(card, bg=colors[index], height=4).pack(fill="x")
        tk.Label(card, text=slot, font=("Segoe UI", 10, "bold"), bg="white", fg="#38536E").pack(anchor="w", padx=15, pady=(13, 1))
        count = tk.Label(card, text="0 / 30", font=("Segoe UI", 18, "bold"), bg="white", fg="#17365F")
        count.pack(anchor="w", padx=15)
        card_labels[slot] = count

    controls = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    controls.pack(fill="x", pady=(19, 13))
    tk.Label(controls, text="Manage member slot", font=("Segoe UI", 12, "bold"), bg="white", fg="#17365F").grid(
        row=0, column=0, columnspan=5, sticky="w", padx=18, pady=(14, 3))
    tk.Label(controls, text="Select a member from the table and assign their preferred workout time.",
             font=("Segoe UI", 9), bg="white", fg="#75859A").grid(row=1, column=0, columnspan=5, sticky="w", padx=18, pady=(0, 10))

    tk.Label(controls, text="Show slot", font=("Segoe UI", 9, "bold"), bg="white", fg="#39546F").grid(row=2, column=0, padx=(18, 7), pady=(0, 5), sticky="w")
    tk.Label(controls, text="Assign selected member to", font=("Segoe UI", 9, "bold"), bg="white", fg="#39546F").grid(row=2, column=1, padx=(8, 7), pady=(0, 5), sticky="w")
    filter_var = tk.StringVar(value="All slots")
    assign_var = tk.StringVar()
    filter_box = ttk.Combobox(controls, textvariable=filter_var, values=("All slots",) + SLOTS,
                              state="readonly", style="Slots.TCombobox", width=21)
    filter_box.grid(row=3, column=0, padx=(18, 8), pady=(0, 15), sticky="w")
    assign_box = ttk.Combobox(controls, textvariable=assign_var, values=SLOTS,
                              state="readonly", style="Slots.TCombobox", width=26)
    assign_box.grid(row=3, column=1, padx=(8, 12), pady=(0, 15), sticky="w")

    table_title = tk.Frame(workspace, bg="#F4F7FB")
    table_title.pack(fill="x", pady=(0, 8))
    tk.Label(table_title, text="Members by slot", font=("Segoe UI", 14, "bold"), bg="#F4F7FB", fg="#17365F").pack(side="left")
    total_label = tk.Label(table_title, text="0 members", font=("Segoe UI", 9, "bold"), bg="#E5F1FF", fg="#0B4EA2", padx=10, pady=5)
    total_label.pack(side="right")

    table_card = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    table_card.pack(fill="both", expand=True)
    table_frame = tk.Frame(table_card, bg="white")
    table_frame.pack(fill="both", expand=True, padx=16, pady=14)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
    scrollbar.pack(side="right", fill="y")
    columns = ("Member ID", "Name", "Department", "Category", "Current Slot")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Slots.Treeview", height=9,
                        yscrollcommand=scrollbar.set)
    scrollbar.config(command=tree.yview)
    widths = {"Member ID": 125, "Name": 280, "Department": 150, "Category": 130, "Current Slot": 210}
    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=widths[column], anchor="w" if column == "Name" else "center")
    tree.pack(fill="both", expand=True)

    def get_members():
        try:
            return load_members()
        except (OSError, ValueError):
            messagebox.showerror("Error", "Member data could not be loaded.", parent=window)
            return []

    def refresh(event=None):
        members = get_members()
        counts = {slot: 0 for slot in SLOTS}
        for member in members:
            if member.get("slot") in counts:
                counts[member["slot"]] += 1
        for slot, label in card_labels.items():
            label.config(text=f"{counts[slot]} / {slot_capacity}")

        for item in tree.get_children():
            tree.delete(item)
        selected_filter = filter_var.get()
        shown = [member for member in members if selected_filter == "All slots" or member.get("slot") == selected_filter]
        for member in shown:
            tree.insert("", "end", values=(member.get("member_id", ""), member.get("name", ""),
                                               member.get("department", ""), member.get("category", ""),
                                               member.get("slot", "Not assigned") or "Not assigned"))
        total_label.config(text=f"{len(shown)} member{'s' if len(shown) != 1 else ''}")

    def use_member_slot(event=None):
        selected = tree.focus()
        if selected:
            assign_var.set(tree.item(selected, "values")[4])

    def assign_slot():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select member", "Select a member from the table first.", parent=window)
            return
        new_slot = assign_var.get()
        if new_slot not in SLOTS:
            messagebox.showwarning("Select slot", "Select a valid gym slot.", parent=window)
            return
        member_id = tree.item(selected, "values")[0]
        members = get_members()
        target = next((member for member in members if member.get("member_id") == member_id), None)
        if not target:
            messagebox.showerror("Error", "Member could not be found.", parent=window)
            return
        current_count = sum(1 for member in members if member.get("slot") == new_slot)
        if target.get("slot") != new_slot and current_count >= slot_capacity:
            messagebox.showerror("Slot full", f"{new_slot} has reached its capacity of {slot_capacity} members.", parent=window)
            return
        target["slot"] = new_slot
        try:
            save_members(members)
        except OSError:
            messagebox.showerror("Error", "Slot assignment could not be saved.", parent=window)
            return
        messagebox.showinfo("Success", f"{target.get('name', 'Member')} was assigned to {new_slot}.", parent=window)
        refresh()

    def button(text, command, bg, fg="white"):
        return tk.Button(controls, text=text, command=command, cursor="hand2", relief="flat", bg=bg, fg=fg,
                         activebackground=bg, activeforeground=fg, font=("Segoe UI", 9, "bold"), padx=12, pady=8)

    button("Assign slot", assign_slot, "#0B4EA2").grid(row=3, column=2, padx=(0, 7), pady=(0, 15), sticky="w")
    button("Refresh", refresh, "#E6EFF9", "#28557F").grid(row=3, column=3, pady=(0, 15), sticky="w")
    filter_box.bind("<<ComboboxSelected>>", refresh)
    tree.bind("<<TreeviewSelect>>", use_member_slot)
    refresh()
