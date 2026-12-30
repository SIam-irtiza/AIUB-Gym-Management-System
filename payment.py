import csv
import json
import os
import tempfile
import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

from utils import BASE_DIR, load_members
from settings import load_settings

PAYMENT_FILE = os.path.join(BASE_DIR, "data", "payments.json")
MPL_CONFIG_DIR = os.path.join(BASE_DIR, ".matplotlib")
os.makedirs(MPL_CONFIG_DIR, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", MPL_CONFIG_DIR)


def payment_month(payment):
    return str(payment.get("billing_month") or payment.get("payment_date", ""))[:7]


def load_payments():
    if not os.path.exists(PAYMENT_FILE):
        os.makedirs(os.path.dirname(PAYMENT_FILE), exist_ok=True)
        with open(PAYMENT_FILE, "w", encoding="utf-8") as file:
            json.dump([], file)
    with open(PAYMENT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_payments(payments):
    with open(PAYMENT_FILE, "w", encoding="utf-8") as file:
        json.dump(payments, file, indent=4)


def open_payments():
    window = tk.Toplevel()
    window.title("AIUB GYM | Monthly Payments")
    window.geometry("1210x790")
    window.configure(bg="#F4F7FB")

    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure("Payment.Treeview", rowheight=36, font=("Segoe UI", 10), background="white",
                    fieldbackground="white", foreground="#314B6B", borderwidth=0)
    style.map("Payment.Treeview", background=[("selected", "#DCEBFC")], foreground=[("selected", "#17365F")])
    style.configure("Payment.Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#EAF1F8",
                    foreground="#38536E", relief="flat", padding=(10, 10))
    style.configure("Payment.TCombobox", padding=7, font=("Segoe UI", 10))

    header = tk.Frame(window, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"),
             bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="Monthly Payment Management", font=("Segoe UI", 23, "bold"),
             bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)
    workspace = tk.Frame(window, bg="#F4F7FB")
    workspace.pack(fill="both", expand=True, padx=28, pady=20)

    try:
        members = load_members()
    except (OSError, ValueError):
        members = []
        messagebox.showerror("Error", "Member data could not be loaded.", parent=window)
    member_map = {f"{m.get('member_id', '')} - {m.get('name', '')}": m for m in members}

    form = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    form.pack(fill="x")
    member_var, name_var = tk.StringVar(), tk.StringVar()
    settings = load_settings()
    default_fee = str(settings.get("monthly_fee", 300))
    amount_var, date_var = tk.StringVar(value=default_fee), tk.StringVar(value=date.today().isoformat())
    billing_month_var = tk.StringVar(value=date.today().strftime("%Y-%m"))
    method_var, status_var = tk.StringVar(value="Cash"), tk.StringVar(value="Paid")

    tk.Label(form, text="Record monthly payment", bg="white", fg="#17365F", font=("Segoe UI", 14, "bold")).grid(
        row=0, column=0, columnspan=6, sticky="w", padx=20, pady=(16, 2))
    tk.Label(form, text="Each member can have one payment record for each billing month.", bg="white", fg="#7B8A9E",
             font=("Segoe UI", 9)).grid(row=1, column=0, columnspan=6, sticky="w", padx=20, pady=(0, 11))

    def label(row, col, text):
        tk.Label(form, text=text, bg="white", fg="#39546F", font=("Segoe UI", 9, "bold")).grid(
            row=row, column=col, padx=(20 if col == 0 else 10, 8), pady=(0, 4), sticky="w")

    label(2, 0, "Select member *")
    label(2, 2, "Member name")
    label(2, 4, "Billing month *")
    member_box = ttk.Combobox(form, textvariable=member_var, values=list(member_map), width=29, state="readonly", style="Payment.TCombobox")
    member_box.grid(row=3, column=0, columnspan=2, padx=(20, 10), pady=(0, 11), sticky="w")
    tk.Entry(form, textvariable=name_var, width=29, state="readonly", font=("Segoe UI", 10), readonlybackground="#F1F6FB", relief="solid", bd=1).grid(
        row=3, column=2, columnspan=2, padx=(10, 10), pady=(0, 11), ipady=7, sticky="w")
    tk.Entry(form, textvariable=billing_month_var, width=19, font=("Segoe UI", 10), relief="solid", bd=1).grid(
        row=3, column=4, columnspan=2, padx=(10, 20), pady=(0, 11), ipady=7, sticky="w")
    label(4, 0, "Monthly fee (Tk) *")
    label(4, 2, "Payment method")
    label(4, 4, "Payment status")
    tk.Entry(form, textvariable=amount_var, width=29, font=("Segoe UI", 10), relief="solid", bd=1).grid(
        row=5, column=0, columnspan=2, padx=(20, 10), pady=(0, 16), ipady=7, sticky="w")
    ttk.Combobox(form, textvariable=method_var, values=["Cash", "bKash", "Nagad", "Card"], width=27, state="readonly", style="Payment.TCombobox").grid(
        row=5, column=2, columnspan=2, padx=(10, 10), pady=(0, 16), sticky="w")
    ttk.Combobox(form, textvariable=status_var, values=["Paid", "Unpaid"], width=17, state="readonly", style="Payment.TCombobox").grid(
        row=5, column=4, columnspan=2, padx=(10, 20), pady=(0, 16), sticky="w")

    def select_member(event=None):
        member = member_map.get(member_var.get())
        name_var.set(member.get("name", "") if member else "")
    member_box.bind("<<ComboboxSelected>>", select_member)

    columns = ("Payment ID", "Member ID", "Name", "Billing Month", "Amount", "Status", "Method", "Payment Date")
    table_title = tk.Frame(workspace, bg="#F4F7FB")
    table_title.pack(fill="x", pady=(19, 9))
    tk.Label(table_title, text="Payment history", font=("Segoe UI", 14, "bold"), bg="#F4F7FB", fg="#17365F").pack(side="left")
    total_label = tk.Label(table_title, text="Total Income: Tk 0.00", font=("Segoe UI", 9, "bold"), fg="#0B4EA2", bg="#E5F1FF", padx=10, pady=5)
    total_label.pack(side="right")
    table_card = tk.Frame(workspace, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    table_card.pack(fill="both", expand=True)
    table_frame = tk.Frame(table_card, bg="white")
    table_frame.pack(fill="both", expand=True, padx=16, pady=15)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
    scrollbar.pack(side="right", fill="y")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10, style="Payment.Treeview", yscrollcommand=scrollbar.set)
    scrollbar.config(command=tree.yview)

    def populate(payments):
        for item in tree.get_children():
            tree.delete(item)
        total = 0.0
        for payment in payments:
            try:
                amount = float(payment.get("amount", 0))
            except (TypeError, ValueError):
                amount = 0.0
            if payment.get("status") == "Paid":
                total += amount
            tree.insert("", "end", values=(payment.get("payment_id", ""), payment.get("member_id", ""), payment.get("member_name", ""), payment_month(payment), f"Tk {amount:,.2f}", payment.get("status", ""), payment.get("method", ""), payment.get("payment_date", "")))
        total_label.config(text=f"Total Income: Tk {total:,.2f}")

    def refresh():
        try:
            search_var.set("")
            populate(load_payments())
        except (OSError, ValueError):
            messagebox.showerror("Error", "Payment history could not be loaded.", parent=window)

    def save_payment():
        member = member_map.get(member_var.get())
        if not member:
            messagebox.showerror("Error", "Select a member.", parent=window)
            return
        try:
            amount = float(amount_var.get().strip())
            date.fromisoformat(date_var.get().strip())
            billing_month = date.fromisoformat(f"{billing_month_var.get().strip()}-01").strftime("%Y-%m")
        except ValueError:
            messagebox.showerror("Error", "Enter a valid fee and billing month (YYYY-MM).", parent=window)
            return
        if amount <= 0:
            messagebox.showerror("Error", "Monthly fee must be greater than zero.", parent=window)
            return
        try:
            payments = load_payments()
            payment_date = date_var.get().strip()
            if any(
                payment.get("member_id") == member.get("member_id")
                and payment_month(payment) == billing_month
                for payment in payments
            ):
                messagebox.showerror(
                    "Error", "This member already has a payment for this billing month.", parent=window
                )
                return

            payment_numbers = []
            for payment in payments:
                try:
                    payment_numbers.append(int(str(payment.get("payment_id", ""))[2:]))
                except ValueError:
                    continue
            payment_id = f"PM{max(payment_numbers, default=0) + 1:04d}"
            payments.append({"payment_id": payment_id, "member_id": member.get("member_id", ""), "member_name": member.get("name", ""), "billing_month": billing_month, "amount": amount, "payment_date": payment_date, "method": method_var.get(), "status": status_var.get()})
            save_payments(payments)
        except (OSError, ValueError):
            messagebox.showerror("Error", "Payment could not be saved.", parent=window)
            return
        messagebox.showinfo("Success", "Payment saved successfully.", parent=window)
        member_var.set(""); name_var.set(""); amount_var.set(default_fee); date_var.set(date.today().isoformat()); billing_month_var.set(date.today().strftime("%Y-%m")); method_var.set("Cash"); status_var.set("Paid")
        refresh()

    def search_payment():
        keyword = search_var.get().strip().lower()
        try:
            payments = load_payments()
        except (OSError, ValueError):
            messagebox.showerror("Error", "Payment history could not be loaded.", parent=window)
            return
        if keyword:
            payments = [p for p in payments if keyword in " ".join((str(p.get("payment_id", "")), str(p.get("member_id", "")), str(p.get("member_name", "")), str(p.get("method", "")), str(p.get("status", "")), payment_month(p))).lower()]
        populate(payments)

    def delete_payment():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a payment first.", parent=window)
            return
        payment_id = tree.item(selected, "values")[0]
        if not messagebox.askyesno("Delete", f"Delete payment {payment_id}?", parent=window):
            return
        try:
            save_payments([p for p in load_payments() if p.get("payment_id") != payment_id])
        except (OSError, ValueError):
            messagebox.showerror("Error", "Payment could not be deleted.", parent=window)
            return
        refresh()
        tree.selection_remove(tree.selection())

    def view_payment():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a payment first.", parent=window)
            return
        values = tree.item(selected, "values")
        details = "\n\n".join(f"{column}: {value}" for column, value in zip(columns, values))
        messagebox.showinfo("Payment Details", details, parent=window)

    def selected_payment():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a payment first.", parent=window)
            return None
        payment_id = tree.item(selected, "values")[0]
        try:
            return next(payment for payment in load_payments() if payment.get("payment_id") == payment_id)
        except (OSError, ValueError, StopIteration):
            messagebox.showerror("Error", "Payment details could not be loaded.", parent=window)
            return None

    def edit_payment():
        payment = selected_payment()
        if not payment:
            return
        edit = tk.Toplevel(window)
        edit.title("Edit Monthly Payment")
        edit.geometry("520x560")
        edit.configure(bg="#F5F7FA")
        tk.Label(edit, text="EDIT PAYMENT", font=("Segoe UI", 18, "bold"), fg="#0B4EA2", bg="#F5F7FA").pack(pady=18)
        form_edit = tk.Frame(edit, bg="white", bd=1, relief="solid")
        form_edit.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        amount_edit = tk.StringVar(value=str(payment.get("amount", "")))
        date_edit = tk.StringVar(value=payment.get("payment_date", ""))
        billing_month_edit = tk.StringVar(value=payment_month(payment))
        method_edit = tk.StringVar(value=payment.get("method", "Cash"))
        status_edit = tk.StringVar(value=payment.get("status", "Paid"))
        fields = (("Member", payment.get("member_name", "")), ("Amount (Tk)", amount_edit), ("Billing Month", billing_month_edit), ("Payment Date", date_edit))
        for row, (label_text, value) in enumerate(fields):
            tk.Label(form_edit, text=label_text, bg="white").grid(row=row, column=0, padx=20, pady=12, sticky="w")
            if isinstance(value, tk.StringVar):
                tk.Entry(form_edit, textvariable=value, width=28).grid(row=row, column=1, padx=20, pady=12)
            else:
                tk.Label(form_edit, text=value, bg="white").grid(row=row, column=1, padx=20, pady=12, sticky="w")
        tk.Label(form_edit, text="Method", bg="white").grid(row=4, column=0, padx=20, pady=12, sticky="w")
        ttk.Combobox(form_edit, textvariable=method_edit, values=["Cash", "bKash", "Nagad", "Card"], width=25, state="readonly").grid(row=4, column=1, padx=20, pady=12)
        tk.Label(form_edit, text="Status", bg="white").grid(row=5, column=0, padx=20, pady=12, sticky="w")
        ttk.Combobox(form_edit, textvariable=status_edit, values=["Paid", "Unpaid"], width=25, state="readonly").grid(row=5, column=1, padx=20, pady=12)

        def update_payment():
            try:
                amount = float(amount_edit.get().strip())
                payment_date = date.fromisoformat(date_edit.get().strip()).isoformat()
                billing_month = date.fromisoformat(f"{billing_month_edit.get().strip()}-01").strftime("%Y-%m")
            except ValueError:
                messagebox.showerror("Error", "Enter a valid amount, payment date, and billing month (YYYY-MM).", parent=edit)
                return
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be greater than zero.", parent=edit)
                return
            try:
                payments = load_payments()
                if any(p.get("member_id") == payment.get("member_id") and payment_month(p) == billing_month and p.get("payment_id") != payment.get("payment_id") for p in payments):
                    messagebox.showerror("Error", "This member already has a payment for this billing month.", parent=edit)
                    return
                for record in payments:
                    if record.get("payment_id") == payment.get("payment_id"):
                        record.update({"amount": amount, "payment_date": payment_date, "billing_month": billing_month, "method": method_edit.get(), "status": status_edit.get()})
                        break
                save_payments(payments)
            except (OSError, ValueError):
                messagebox.showerror("Error", "Payment could not be updated.", parent=edit)
                return
            edit.destroy()
            refresh()
            messagebox.showinfo("Success", "Payment updated successfully.", parent=window)

        tk.Button(form_edit, text="Update Payment", command=update_payment, bg="#0B4EA2", fg="white").grid(row=6, column=0, columnspan=2, pady=20)

    def filter_by_month(event=None):
        month = month_var.get()
        if not month:
            refresh()
            return
        try:
            populate([payment for payment in load_payments() if payment_month(payment) == month])
        except (OSError, ValueError):
            messagebox.showerror("Error", "Payment history could not be loaded.", parent=window)

    def monthly_income_report():
        try:
            payments = load_payments()
        except (OSError, ValueError):
            messagebox.showerror("Error", "Payment history could not be loaded.", parent=window)
            return
        totals = {}
        for payment in payments:
            if payment.get("status") == "Paid":
                try:
                    month = payment_month(payment)
                    totals[month] = totals.get(month, 0) + float(payment.get("amount", 0))
                except (TypeError, ValueError):
                    continue
        report = "\n".join(f"{month}: {amount:.2f} Tk" for month, amount in sorted(totals.items())) or "No paid payments found."
        messagebox.showinfo("Monthly Income Report", report, parent=window)

    def income_chart():
        try:
            import numpy as np
            import matplotlib.pyplot as plt
            payments = load_payments()
        except (ImportError, OSError, ValueError):
            messagebox.showerror("Error", "Income chart could not be generated.", parent=window)
            return
        totals = {}
        for payment in payments:
            if payment.get("status") == "Paid":
                try:
                    month = payment_month(payment)
                    totals[month] = totals.get(month, 0) + float(payment.get("amount", 0))
                except (TypeError, ValueError):
                    continue
        if not totals:
            messagebox.showwarning("Warning", "No paid payments available for a chart.", parent=window)
            return
        months = sorted(totals)
        values = np.array([totals[month] for month in months])
        plt.figure("Monthly Income")
        plt.bar(months, values, color="#0B4EA2")
        plt.title("Monthly Income Report")
        plt.xlabel("Month")
        plt.ylabel("Income (Tk)")
        plt.tight_layout()
        plt.show()

    def due_list():
        current_month = date.today().strftime("%Y-%m")
        try:
            paid_ids = {p.get("member_id") for p in load_payments() if p.get("status") == "Paid" and payment_month(p) == current_month}
            due_members = [m for m in load_members() if m.get("member_id") not in paid_ids]
        except (OSError, ValueError):
            messagebox.showerror("Error", "Outstanding due list could not be loaded.", parent=window)
            return
        due_window = tk.Toplevel(window)
        due_window.title(f"Outstanding Due List - {current_month}")
        due_window.geometry("650x450")
        due_tree = ttk.Treeview(due_window, columns=("Member ID", "Name", "Phone", "Due"), show="headings")
        for column in ("Member ID", "Name", "Phone", "Due"):
            due_tree.heading(column, text=column)
            due_tree.column(column, width=150, anchor="center")
        for member in due_members:
            due_tree.insert("", "end", values=(member.get("member_id", ""), member.get("name", ""), member.get("phone", ""), "300.00 Tk"))
        due_tree.pack(fill="both", expand=True, padx=20, pady=20)

    def create_pdf_receipt(payment, filename):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        pdf = canvas.Canvas(filename, pagesize=A4)
        pdf.setTitle(f"Receipt {payment.get('payment_id', '')}")
        pdf.setFont("Helvetica-Bold", 18)
        pdf.drawString(72, 780, "AIUB GYM Payment Receipt")
        pdf.setFont("Helvetica", 12)
        y = 735
        for label_text, value in (("Payment ID", payment.get("payment_id", "")), ("Member ID", payment.get("member_id", "")), ("Name", payment.get("member_name", "")), ("Billing Month", payment_month(payment)), ("Amount", payment.get("amount", "")), ("Payment Date", payment.get("payment_date", "")), ("Method", payment.get("method", "")), ("Status", payment.get("status", ""))):
            pdf.drawString(72, y, f"{label_text}: {value}")
            y -= 28
        pdf.save()

    def download_pdf_receipt():
        payment = selected_payment()
        if not payment:
            return
        filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF File", "*.pdf")], parent=window)
        if not filename:
            return
        try:
            create_pdf_receipt(payment, filename)
        except (ImportError, OSError):
            messagebox.showerror("Error", "PDF receipt could not be created.", parent=window)
            return
        messagebox.showinfo("Success", "PDF receipt downloaded successfully.", parent=window)

    def print_receipt():
        payment = selected_payment()
        if not payment:
            return
        filename = os.path.join(tempfile.gettempdir(), f"{payment.get('payment_id', 'receipt')}.pdf")
        try:
            create_pdf_receipt(payment, filename)
            os.startfile(filename, "print")
        except (AttributeError, ImportError, OSError):
            messagebox.showerror("Error", "Receipt could not be sent to the printer.", parent=window)

    def export_csv():
        try:
            payments = load_payments()
        except (OSError, ValueError):
            messagebox.showerror("Error", "Payment history could not be loaded.", parent=window)
            return
        if not payments:
            messagebox.showwarning("Warning", "No payment data available.", parent=window)
            return
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV File", "*.csv")], parent=window
        )
        if not filename:
            return
        try:
            with open(filename, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(columns)
                for payment in payments:
                    writer.writerow([
                        payment.get("payment_id", ""), payment.get("member_id", ""),
                        payment.get("member_name", ""), payment_month(payment), payment.get("amount", ""),
                        payment.get("status", ""), payment.get("method", ""), payment.get("payment_date", ""),
                    ])
        except OSError:
            messagebox.showerror("Error", "CSV file could not be saved.", parent=window)
            return
        messagebox.showinfo("Success", "Payment CSV exported successfully.", parent=window)

    def sort_column(column, reverse):
        rows = [(tree.set(item, column), item) for item in tree.get_children("")]
        if column == "Amount":
            rows.sort(key=lambda row: float((row[0] or "0").replace("Tk", "").replace(",", "").strip()), reverse=reverse)
        else:
            rows.sort(key=lambda row: row[0].lower(), reverse=reverse)
        for index, (_, item) in enumerate(rows):
            tree.move(item, "", index)
        tree.heading(column, command=lambda: sort_column(column, not reverse))

    for column in columns:
        tree.heading(column, text=column, command=lambda col=column: sort_column(col, False))
        widths = {"Payment ID": 105, "Member ID": 100, "Name": 190, "Billing Month": 110,
                  "Amount": 110, "Status": 90, "Method": 90, "Payment Date": 110}
        tree.column(column, width=widths[column], anchor="w" if column == "Name" else "center")
    tree.pack(fill="both", expand=True)
    tree.bind("<Double-1>", lambda event: view_payment())

    tk.Button(form, text="Save monthly payment", command=save_payment, cursor="hand2", relief="flat",
              bg="#0B4EA2", fg="white", activebackground="#083A7B", activeforeground="white",
              font=("Segoe UI", 10, "bold"), padx=16, pady=9).grid(row=6, column=4, columnspan=2, padx=(10, 20), pady=(0, 15), sticky="e")

    actions = tk.Frame(workspace, bg="#F4F7FB")
    actions.pack(fill="x", pady=(13, 0))
    search_var = tk.StringVar()
    month_var = tk.StringVar(value=date.today().strftime("%Y-%m"))
    try:
        available_months = sorted({payment_month(payment) for payment in load_payments() if payment_month(payment)} | {date.today().strftime("%Y-%m")}, reverse=True)
    except (OSError, ValueError):
        available_months = [date.today().strftime("%Y-%m")]

    def action_button(parent, text, command, background="#E6EFF9", foreground="#28557F"):
        return tk.Button(parent, text=text, command=command, cursor="hand2", relief="flat", bg=background, fg=foreground,
                         activebackground=background, activeforeground=foreground, font=("Segoe UI", 9, "bold"), padx=10, pady=8)

    search_entry = tk.Entry(actions, textvariable=search_var, width=23, font=("Segoe UI", 10), relief="solid", bd=1)
    search_entry.pack(side="left", ipady=6)
    search_entry.bind("<Return>", lambda event: search_payment())
    action_button(actions, "Search", search_payment, "#0B4EA2", "white").pack(side="left", padx=7)
    ttk.Combobox(actions, textvariable=month_var, values=available_months, width=10, state="readonly", style="Payment.TCombobox").pack(side="left")
    action_button(actions, "Filter month", filter_by_month).pack(side="left", padx=7)
    action_button(actions, "All payments", refresh).pack(side="left")
    action_button(actions, "View", view_payment).pack(side="left", padx=(18, 5))
    action_button(actions, "Edit", edit_payment).pack(side="left")
    action_button(actions, "Delete", delete_payment, "#FCE8E8", "#B64040").pack(side="left", padx=5)

    reports = tk.Frame(workspace, bg="#F4F7FB")
    reports.pack(fill="x", pady=(7, 0))
    tk.Label(reports, text="Reports", bg="#F4F7FB", fg="#526B84", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(2, 9))
    action_button(reports, "Monthly income", monthly_income_report).pack(side="left")
    action_button(reports, "Income chart", income_chart).pack(side="left", padx=6)
    action_button(reports, "Due list", due_list).pack(side="left")
    action_button(reports, "Export CSV", export_csv).pack(side="right")
    action_button(reports, "PDF receipt", download_pdf_receipt).pack(side="right", padx=6)
    action_button(reports, "Print receipt", print_receipt).pack(side="right")
    filter_by_month()
