import calendar
import json
import os
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from utils import BASE_DIR, load_members


ATTENDANCE_FILE = os.path.join(BASE_DIR, "data", "attendance.json")


def load_attendance():
    if not os.path.exists(ATTENDANCE_FILE):
        os.makedirs(os.path.dirname(ATTENDANCE_FILE), exist_ok=True)
        with open(ATTENDANCE_FILE, "w", encoding="utf-8") as file:
            json.dump([], file)
    with open(ATTENDANCE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_attendance(records):
    with open(ATTENDANCE_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def open_attendance():
    window = tk.Toplevel()
    window.title("AIUB GYM | Attendance")
    window.geometry("1180x760")
    window.configure(bg="#F4F7FB")

    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure("Attendance.Treeview", rowheight=36, font=("Segoe UI", 10), background="white",
                    fieldbackground="white", foreground="#314B6B", borderwidth=0)
    style.map("Attendance.Treeview", background=[("selected", "#DCEBFC")], foreground=[("selected", "#17365F")])
    style.configure("Attendance.Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#EAF1F8",
                    foreground="#38536E", relief="flat", padding=(10, 10))
    style.configure("Attendance.TCombobox", padding=7, font=("Segoe UI", 10))

    header = tk.Frame(window, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"),
             bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="Attendance Management", font=("Segoe UI", 23, "bold"),
             bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)

    workspace = tk.Frame(window, bg="#F4F7FB")
    workspace.pack(fill="both", expand=True, padx=28, pady=20)

    try:
        members = load_members()
    except (OSError, ValueError):
        members = []
        messagebox.showerror("Error", "Member data could not be loaded.", parent=window)
    member_map = {f"{member.get('member_id', '')} - {member.get('name', '')}": member for member in members}

    form = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    form.pack(fill="x")
    member_var, name_var = tk.StringVar(), tk.StringVar()
    tk.Label(form, text="Record attendance", bg="white", fg="#17365F", font=("Segoe UI", 14, "bold")).grid(
        row=0, column=0, columnspan=4, sticky="w", padx=20, pady=(17, 2)
    )
    tk.Label(form, text="Select a member, then record their gym entry or exit.", bg="white", fg="#7B8A9E",
             font=("Segoe UI", 9)).grid(row=1, column=0, columnspan=4, sticky="w", padx=20, pady=(0, 12))
    tk.Label(form, text="Select member", bg="white", fg="#39546F", font=("Segoe UI", 10, "bold")).grid(
        row=2, column=0, padx=(20, 8), pady=(0, 5), sticky="w")
    tk.Label(form, text="Member name", bg="white", fg="#39546F", font=("Segoe UI", 10, "bold")).grid(
        row=2, column=1, padx=(10, 8), pady=(0, 5), sticky="w")
    member_box = ttk.Combobox(form, textvariable=member_var, values=list(member_map), state="readonly",
                              style="Attendance.TCombobox", width=35)
    member_box.grid(row=3, column=0, padx=(20, 10), pady=(0, 17), sticky="w")
    name_entry = tk.Entry(form, textvariable=name_var, state="readonly", width=31, font=("Segoe UI", 10),
                          readonlybackground="#F1F6FB", relief="solid", bd=1)
    name_entry.grid(row=3, column=1, padx=(10, 20), pady=(0, 17), ipady=7, sticky="w")

    def select_member(event=None):
        member = member_map.get(member_var.get())
        name_var.set(member.get("name", "") if member else "")
    member_box.bind("<<ComboboxSelected>>", select_member)

    columns = ("Attendance ID", "Member ID", "Name", "Date", "Check In", "Check Out", "Status")
    table_title = tk.Frame(workspace, bg="#F4F7FB")
    table_title.pack(fill="x", pady=(19, 9))
    tk.Label(table_title, text="Attendance records", font=("Segoe UI", 14, "bold"), bg="#F4F7FB", fg="#17365F").pack(side="left")
    summary = tk.Label(table_title, text="Daily Attendance: 0", font=("Segoe UI", 9, "bold"),
                       fg="#0B4EA2", bg="#E5F1FF", padx=10, pady=5)
    summary.pack(side="right")

    table_card = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    table_card.pack(fill="both", expand=True)
    table_frame = tk.Frame(table_card, bg="white")
    table_frame.pack(fill="both", expand=True, padx=16, pady=15)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
    scrollbar.pack(side="right", fill="y")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Attendance.Treeview", height=11,
                        yscrollcommand=scrollbar.set)
    scrollbar.config(command=tree.yview)
    widths = {"Attendance ID": 115, "Member ID": 105, "Name": 220, "Date": 115, "Check In": 120, "Check Out": 120, "Status": 130}
    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=widths[column], anchor="w" if column == "Name" else "center")
    tree.pack(fill="both", expand=True)

    def populate(records, label=None):
        for item in tree.get_children():
            tree.delete(item)
        for record in records:
            tree.insert("", "end", values=(
                record.get("attendance_id", ""), record.get("member_id", ""), record.get("member_name", ""),
                record.get("attendance_date", ""), record.get("check_in", ""), record.get("check_out", ""),
                "Checked Out" if record.get("check_out") else "Checked In",
            ))
        summary.config(text=label or f"Daily Attendance: {len(records)}")

    def daily_attendance():
        today = date.today().isoformat()
        try:
            records = [record for record in load_attendance() if record.get("attendance_date") == today]
        except (OSError, ValueError):
            messagebox.showerror("Error", "Attendance data could not be loaded.", parent=window)
            return
        populate(records, f"Daily Attendance ({today}): {len(records)}")

    def check_in():
        member = member_map.get(member_var.get())
        if not member:
            messagebox.showerror("Error", "Select a member.", parent=window)
            return
        today = date.today().isoformat()
        try:
            records = load_attendance()
            if any(record.get("member_id") == member.get("member_id") and record.get("attendance_date") == today for record in records):
                messagebox.showerror("Error", "This member has already checked in today.", parent=window)
                return
            numbers = []
            for record in records:
                try:
                    numbers.append(int(str(record.get("attendance_id", ""))[2:]))
                except ValueError:
                    continue
            records.append({
                "attendance_id": f"AT{max(numbers, default=0) + 1:04d}",
                "member_id": member.get("member_id", ""), "member_name": member.get("name", ""),
                "attendance_date": today, "check_in": datetime.now().strftime("%I:%M:%S %p"), "check_out": "",
            })
            save_attendance(records)
        except (OSError, ValueError):
            messagebox.showerror("Error", "Check in could not be saved.", parent=window)
            return
        messagebox.showinfo("Success", "Check in recorded successfully.", parent=window)
        daily_attendance()

    def check_out():
        member = member_map.get(member_var.get())
        if not member:
            messagebox.showerror("Error", "Select a member.", parent=window)
            return
        today = date.today().isoformat()
        try:
            records = load_attendance()
            record = next((record for record in reversed(records) if record.get("member_id") == member.get("member_id") and record.get("attendance_date") == today and not record.get("check_out")), None)
            if not record:
                messagebox.showerror("Error", "No active check in found for this member today.", parent=window)
                return
            record["check_out"] = datetime.now().strftime("%I:%M:%S %p")
            save_attendance(records)
        except (OSError, ValueError):
            messagebox.showerror("Error", "Check out could not be saved.", parent=window)
            return
        messagebox.showinfo("Success", "Check out recorded successfully.", parent=window)
        daily_attendance()

    def monthly_report():
        month = month_var.get()
        if not month:
            messagebox.showwarning("Warning", "Select a month.", parent=window)
            return
        try:
            records = [record for record in load_attendance() if str(record.get("attendance_date", "")).startswith(month)]
        except (OSError, ValueError):
            messagebox.showerror("Error", "Attendance data could not be loaded.", parent=window)
            return
        populate(records, f"Monthly Attendance ({month}): {len(records)}")

    def attendance_percentage():
        month = month_var.get() or date.today().strftime("%Y-%m")
        try:
            year, month_number = map(int, month.split("-"))
            total_days = calendar.monthrange(year, month_number)[1]
            records = [record for record in load_attendance() if str(record.get("attendance_date", "")).startswith(month)]
        except (OSError, ValueError):
            messagebox.showerror("Error", "Select a valid month (YYYY-MM).", parent=window)
            return
        counts = {}
        for record in records:
            member_id = record.get("member_id", "")
            counts[member_id] = counts.get(member_id, 0) + 1
        report = tk.Toplevel(window)
        report.title(f"Attendance Percentage - {month}")
        report.geometry("700x500")
        report.configure(bg="#F4F7FB")
        tk.Label(report, text=f"Attendance percentage · {month}", font=("Segoe UI", 17, "bold"),
                 bg="#F4F7FB", fg="#17365F").pack(anchor="w", padx=22, pady=(20, 12))
        report_tree = ttk.Treeview(report, style="Attendance.Treeview", columns=("Member ID", "Name", "Days Present", "Percentage"), show="headings")
        for column in ("Member ID", "Name", "Days Present", "Percentage"):
            report_tree.heading(column, text=column)
            report_tree.column(column, width=160, anchor="center")
        for member in members:
            member_id = member.get("member_id", "")
            present = counts.get(member_id, 0)
            report_tree.insert("", "end", values=(member_id, member.get("name", ""), present, f"{(present / total_days) * 100:.2f}%"))
        report_tree.pack(fill="both", expand=True, padx=22, pady=(0, 22))

    def action_button(parent, text, command, background, foreground="white"):
        return tk.Button(parent, text=text, command=command, cursor="hand2", relief="flat", bg=background, fg=foreground,
                         activebackground=background, activeforeground=foreground, font=("Segoe UI", 9, "bold"), padx=13, pady=9)

    buttons = tk.Frame(form, bg="white")
    buttons.grid(row=3, column=2, rowspan=1, columnspan=2, padx=(0, 18), pady=(0, 17), sticky="e")
    action_button(buttons, "Check in", check_in, "#168663").pack(side="left")
    action_button(buttons, "Check out", check_out, "#D95555").pack(side="left", padx=7)
    action_button(buttons, "Today's list", daily_attendance, "#E6EFF9", "#28557F").pack(side="left")

    actions = tk.Frame(workspace, bg="#F4F7FB")
    actions.pack(fill="x", pady=(13, 0))
    tk.Label(actions, text="Reports", bg="#F4F7FB", fg="#526B84", font=("Segoe UI", 10, "bold")).pack(side="left", padx=(2, 10))
    try:
        months = sorted({str(record.get("attendance_date", ""))[:7] for record in load_attendance() if record.get("attendance_date")})
    except (OSError, ValueError):
        months = []
    month_var = tk.StringVar(value=date.today().strftime("%Y-%m"))
    ttk.Combobox(actions, textvariable=month_var, values=months, style="Attendance.TCombobox", width=12).pack(side="left")
    action_button(actions, "Monthly report", monthly_report, "#E6EFF9", "#28557F").pack(side="left", padx=8)
    action_button(actions, "Attendance percentage", attendance_percentage, "#E6EFF9", "#28557F").pack(side="left")
    daily_attendance()
