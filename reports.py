import csv
import os
import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

from attendance import load_attendance
from payment import load_payments, payment_month
from utils import load_members


def open_reports():
    window = tk.Toplevel()
    window.title("AIUB GYM | Reports")
    window.geometry("1180x760")
    window.configure(bg="#F4F7FB")

    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure("Reports.Treeview", rowheight=34, font=("Segoe UI", 10), background="white",
                    fieldbackground="white", foreground="#314B6B", borderwidth=0)
    style.map("Reports.Treeview", background=[("selected", "#DCEBFC")], foreground=[("selected", "#17365F")])
    style.configure("Reports.Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#EAF1F8",
                    foreground="#38536E", relief="flat", padding=(10, 10))
    style.configure("Reports.TCombobox", padding=7, font=("Segoe UI", 10))

    header = tk.Frame(window, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"), bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="Reports & Analytics", font=("Segoe UI", 23, "bold"), bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)

    workspace = tk.Frame(window, bg="#F4F7FB")
    workspace.pack(fill="both", expand=True, padx=28, pady=20)
    controls = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    controls.pack(fill="x")
    tk.Label(controls, text="Report period", font=("Segoe UI", 12, "bold"), bg="white", fg="#17365F").pack(side="left", padx=(18, 10), pady=13)
    month_var = tk.StringVar(value=date.today().strftime("%Y-%m"))
    month_box = ttk.Combobox(controls, textvariable=month_var, state="readonly", style="Reports.TCombobox", width=12)
    month_box.pack(side="left", pady=13)

    cards = tk.Frame(workspace, bg="#F4F7FB")
    cards.pack(fill="x", pady=(18, 18))
    for column in range(4): cards.grid_columnconfigure(column, weight=1)
    card_values = {}
    for index, (name, accent) in enumerate((("Total members", "#0B4EA2"), ("Attendance", "#168663"), ("Paid income", "#7A58D1"), ("Due members", "#D88720"))):
        card = tk.Frame(cards, bg="white", height=113, highlightbackground="#DCE6F1", highlightthickness=1)
        card.grid(row=0, column=index, padx=6, sticky="nsew"); card.grid_propagate(False)
        tk.Frame(card, bg=accent, height=4).pack(fill="x")
        tk.Label(card, text=name.upper(), font=("Segoe UI", 9, "bold"), bg="white", fg="#718198").pack(anchor="w", padx=16, pady=(15, 3))
        value = tk.Label(card, text="0", font=("Segoe UI", 21, "bold"), bg="white", fg="#17365F")
        value.pack(anchor="w", padx=16)
        card_values[name] = value

    reports = tk.Frame(workspace, bg="#F4F7FB")
    reports.pack(fill="both", expand=True)
    payments_card = tk.Frame(reports, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    payments_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
    attendance_card = tk.Frame(reports, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    attendance_card.pack(side="left", fill="both", expand=True, padx=(8, 0))

    tk.Label(payments_card, text="Monthly payment status", font=("Segoe UI", 13, "bold"), bg="white", fg="#17365F").pack(anchor="w", padx=18, pady=(17, 10))
    payment_columns = ("Member ID", "Name", "Amount", "Status")
    payment_tree = ttk.Treeview(payments_card, columns=payment_columns, show="headings", style="Reports.Treeview", height=11)
    for column, width in zip(payment_columns, (105, 180, 100, 85)):
        payment_tree.heading(column, text=column); payment_tree.column(column, width=width, anchor="w" if column == "Name" else "center")
    payment_tree.pack(fill="both", expand=True, padx=18, pady=(0, 17))

    tk.Label(attendance_card, text="Monthly attendance", font=("Segoe UI", 13, "bold"), bg="white", fg="#17365F").pack(anchor="w", padx=18, pady=(17, 10))
    attendance_columns = ("Member ID", "Name", "Days Present", "Rate")
    attendance_tree = ttk.Treeview(attendance_card, columns=attendance_columns, show="headings", style="Reports.Treeview", height=11)
    for column, width in zip(attendance_columns, (105, 180, 105, 75)):
        attendance_tree.heading(column, text=column); attendance_tree.column(column, width=width, anchor="w" if column == "Name" else "center")
    attendance_tree.pack(fill="both", expand=True, padx=18, pady=(0, 17))

    report_state = {"members": [], "payments": [], "attendance": []}

    def safe_load(loader, name):
        try:
            return loader()
        except (OSError, ValueError):
            messagebox.showerror("Error", f"{name} data could not be loaded.", parent=window)
            return []

    def populate():
        month = month_var.get()
        members = safe_load(load_members, "Member")
        payments = [item for item in safe_load(load_payments, "Payment") if payment_month(item) == month]
        attendance = [item for item in safe_load(load_attendance, "Attendance") if str(item.get("attendance_date", "")).startswith(month)]
        report_state.update({"members": members, "payments": payments, "attendance": attendance})
        paid = sum(float(item.get("amount", 0) or 0) for item in payments if item.get("status") == "Paid")
        paid_ids = {item.get("member_id") for item in payments if item.get("status") == "Paid"}
        card_values["Total members"].config(text=str(len(members)))
        card_values["Attendance"].config(text=str(len(attendance)))
        card_values["Paid income"].config(text=f"Tk {paid:,.0f}")
        card_values["Due members"].config(text=str(len([member for member in members if member.get("member_id") not in paid_ids])))
        for item in payment_tree.get_children(): payment_tree.delete(item)
        for payment in payments:
            payment_tree.insert("", "end", values=(payment.get("member_id", ""), payment.get("member_name", ""), f"Tk {float(payment.get('amount', 0) or 0):,.2f}", payment.get("status", "")))
        counts = {}
        for record in attendance: counts[record.get("member_id", "")] = counts.get(record.get("member_id", ""), 0) + 1
        for item in attendance_tree.get_children(): attendance_tree.delete(item)
        for member in members:
            present = counts.get(member.get("member_id", ""), 0)
            attendance_tree.insert("", "end", values=(member.get("member_id", ""), member.get("name", ""), present, f"{present / 30 * 100:.1f}%"))

    def export_report():
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV File", "*.csv")], parent=window)
        if not filename: return
        try:
            with open(filename, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["AIUB GYM Report", month_var.get()])
                writer.writerow([]); writer.writerow(["Payment status"])
                writer.writerow(payment_columns)
                for item in payment_tree.get_children(): writer.writerow(payment_tree.item(item, "values"))
                writer.writerow([]); writer.writerow(["Attendance"])
                writer.writerow(attendance_columns)
                for item in attendance_tree.get_children(): writer.writerow(attendance_tree.item(item, "values"))
        except OSError:
            messagebox.showerror("Error", "Report could not be exported.", parent=window); return
        messagebox.showinfo("Success", "Report exported successfully.", parent=window)

    tk.Button(controls, text="Refresh report", command=populate, cursor="hand2", relief="flat", bg="#0B4EA2", fg="white", activebackground="#083A7B", activeforeground="white", font=("Segoe UI", 9, "bold"), padx=13, pady=8).pack(side="left", padx=8, pady=13)
    tk.Button(controls, text="Export CSV", command=export_report, cursor="hand2", relief="flat", bg="#E6EFF9", fg="#28557F", font=("Segoe UI", 9, "bold"), padx=13, pady=8).pack(side="right", padx=18, pady=13)
    month_box.bind("<<ComboboxSelected>>", lambda event: populate())
    months = {date.today().strftime("%Y-%m")}
    for payment in safe_load(load_payments, "Payment"): months.add(payment_month(payment))
    for record in safe_load(load_attendance, "Attendance"): months.add(str(record.get("attendance_date", ""))[:7])
    month_box.config(values=sorted((month for month in months if month), reverse=True))
    populate()
