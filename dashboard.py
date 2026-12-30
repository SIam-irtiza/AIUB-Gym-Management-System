import tkinter as tk
from datetime import date

from attendance import load_attendance, open_attendance
from config import APP_TITLE, WINDOW_HEIGHT, WINDOW_WIDTH
from gym_slots import open_gym_slots
from trainers import open_trainers
from equipment import open_equipment
from reports import open_reports
from settings import get_gym_name, open_settings
from members import open_members
from payment import load_payments, open_payments, payment_month
from register import open_register
from utils import load_members


content_title = None
content_frame = None


def logout(window):
    window.destroy()


def safe_load(loader):
    try:
        return loader()
    except (OSError, ValueError):
        return []


def get_dashboard_data():
    """Return dashboard numbers calculated from the application's saved data."""
    today = date.today().isoformat()
    current_month = today[:7]
    members = safe_load(load_members)
    attendance = safe_load(load_attendance)
    payments = safe_load(load_payments)
    today_attendance = [item for item in attendance if item.get("attendance_date") == today]
    monthly_income = sum(
        float(item.get("amount", 0) or 0)
        for item in payments
        if payment_month(item) == current_month and item.get("status") == "Paid"
    )
    pending = sum(1 for item in payments if item.get("status") != "Paid")
    return members, attendance, payments, (len(members), len(today_attendance), monthly_income, pending)


def show_message(title):
    if title == "Payments":
        open_payments()
        return
    if title == "Attendance":
        open_attendance()
        return
    if title == "Dashboard":
        render_dashboard()
        return

    content_title.config(text=title)
    for widget in content_frame.winfo_children():
        widget.destroy()
    tk.Label(content_frame, text=f"{title} module is coming soon", font=("Segoe UI", 20, "bold"),
             fg="#17365F", bg="#F4F7FB").pack(pady=(140, 8))
    tk.Label(content_frame, text="This feature will be available in a future update.", font=("Segoe UI", 11),
             fg="#73839A", bg="#F4F7FB").pack()


def make_card(parent, column, title, value, description, accent):
    card = tk.Frame(parent, bg="white", width=205, height=142, highlightbackground="#DEE7F1", highlightthickness=1)
    card.grid(row=0, column=column, padx=7, sticky="nsew")
    card.grid_propagate(False)
    tk.Frame(card, bg=accent, width=5).place(x=0, y=0, relheight=1)
    tk.Label(card, text=title.upper(), font=("Segoe UI", 9, "bold"), bg="white", fg="#718198").place(x=20, y=20)
    tk.Label(card, text=value, font=("Segoe UI", 23, "bold"), bg="white", fg="#17365F").place(x=20, y=46)
    tk.Label(card, text=description, font=("Segoe UI", 9), bg="white", fg="#8190A4").place(x=20, y=104)


def render_dashboard():
    content_title.config(text="Dashboard overview")
    for widget in content_frame.winfo_children():
        widget.destroy()

    members, attendance, payments, values = get_dashboard_data()
    total_members, today_attendance, monthly_income, pending = values

    top = tk.Frame(content_frame, bg="#F4F7FB")
    top.pack(fill="x", pady=(2, 18))
    tk.Label(top, text="Welcome back, Admin", font=("Segoe UI", 11), bg="#F4F7FB", fg="#6B7B90").pack(side="left")
    tk.Button(top, text="↻  Refresh", command=render_dashboard, cursor="hand2", relief="flat",
              bg="#E3EDFA", fg="#0B4EA2", font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="right")

    cards = tk.Frame(content_frame, bg="#F4F7FB")
    cards.pack(fill="x")
    for col in range(4):
        cards.grid_columnconfigure(col, weight=1)
    make_card(cards, 0, "Total members", str(total_members), "Registered members", "#0B4EA2")
    make_card(cards, 1, "Today's attendance", str(today_attendance), "Checked in today", "#18A475")
    make_card(cards, 2, "Monthly income", f"Tk {monthly_income:,.0f}", "Paid this month", "#7A58D1")
    make_card(cards, 3, "Pending payments", str(pending), "Requires follow-up", "#E79A2D")

    lower = tk.Frame(content_frame, bg="#F4F7FB")
    lower.pack(fill="both", expand=True, pady=(20, 0))
    activity = tk.Frame(lower, bg="white", highlightbackground="#DEE7F1", highlightthickness=1)
    activity.pack(side="left", fill="both", expand=True, padx=(0, 10))
    actions = tk.Frame(lower, bg="white", width=220, highlightbackground="#DEE7F1", highlightthickness=1)
    actions.pack(side="right", fill="y")
    actions.pack_propagate(False)

    tk.Label(activity, text="Recent activity", font=("Segoe UI", 14, "bold"), bg="white", fg="#17365F").pack(anchor="w", padx=22, pady=(20, 4))
    tk.Label(activity, text="Latest attendance and payment updates", font=("Segoe UI", 9), bg="white", fg="#7B8A9E").pack(anchor="w", padx=22, pady=(0, 12))
    tk.Frame(activity, height=1, bg="#E7EDF4").pack(fill="x", padx=22)
    activity_items = []
    for item in attendance[-3:][::-1]:
        activity_items.append(("Attendance", item.get("member_name", "Member"), item.get("attendance_date", ""), "#18A475"))
    for item in payments[-3:][::-1]:
        activity_items.append(("Payment", item.get("member_name", "Member"), f"Tk {item.get('amount', 0)} · {item.get('status', '')}", "#7A58D1"))
    if not activity_items:
        tk.Label(activity, text="No activity recorded yet.", font=("Segoe UI", 11), bg="white", fg="#7B8A9E").pack(pady=55)
    else:
        for kind, name, detail, color in activity_items[:5]:
            row = tk.Frame(activity, bg="white")
            row.pack(fill="x", padx=22, pady=7)
            tk.Label(row, text=kind[:1], font=("Segoe UI", 10, "bold"), bg=color, fg="white", width=3, pady=3).pack(side="left")
            text = tk.Frame(row, bg="white")
            text.pack(side="left", padx=10)
            tk.Label(text, text=name, font=("Segoe UI", 10, "bold"), bg="white", fg="#314B6B").pack(anchor="w")
            tk.Label(text, text=f"{kind} · {detail}", font=("Segoe UI", 8), bg="white", fg="#8492A4").pack(anchor="w")

    tk.Label(actions, text="Quick actions", font=("Segoe UI", 14, "bold"), bg="white", fg="#17365F").pack(anchor="w", padx=20, pady=(20, 8))
    tk.Label(actions, text="Manage gym activity faster", font=("Segoe UI", 9), bg="white", fg="#7B8A9E").pack(anchor="w", padx=20, pady=(0, 18))
    for label, command, primary in [
        ("+  Register member", open_register, True),
        ("View member list", open_members, False),
        ("Record attendance", open_attendance, False),
        ("Manage payments", open_payments, False),
    ]:
        tk.Button(actions, text=label, command=command, cursor="hand2", anchor="w", relief="flat",
                  bg="#0B4EA2" if primary else "#EDF3FA", fg="white" if primary else "#315476",
                  activebackground="#083A7B" if primary else "#DCE8F6", activeforeground="white",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=9).pack(fill="x", padx=20, pady=5)


def open_dashboard():
    global content_title, content_frame
    root = tk.Tk()
    root.title(APP_TITLE + " | Admin Dashboard")
    root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    root.configure(bg="#F4F7FB")
    root.resizable(False, False)

    header = tk.Frame(root, bg="#0B4EA2", height=72)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text=get_gym_name().upper(), bg="#0B4EA2", fg="white", font=("Segoe UI", 18, "bold")).pack(side="left", padx=28)
    tk.Label(header, text="ADMIN PORTAL", bg="#0B4EA2", fg="#BFD8FF", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 20))
    tk.Button(header, text="Logout", command=lambda: logout(root), cursor="hand2", relief="flat",
              bg="#D74F56", fg="white", activebackground="#BE3C44", activeforeground="white",
              font=("Segoe UI", 9, "bold"), padx=16, pady=8).pack(side="right", padx=28, pady=16)

    body = tk.Frame(root, bg="#F4F7FB")
    body.pack(fill="both", expand=True)
    sidebar = tk.Frame(body, bg="#142B4A", width=235)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)
    tk.Label(sidebar, text="MAIN MENU", bg="#142B4A", fg="#91A9C6", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=24, pady=(28, 12))
    for label, command in [
        ("Dashboard", lambda: show_message("Dashboard")), ("Member registration", open_register),
        ("Member list", open_members), ("Payments", lambda: show_message("Payments")),
        ("Attendance", lambda: show_message("Attendance")), ("Gym slots", open_gym_slots),
        ("Trainers", open_trainers), ("Equipment", open_equipment),
        ("Reports", open_reports), ("Settings", open_settings),
    ]:
        tk.Button(sidebar, text=label, command=command, cursor="hand2", anchor="w", relief="flat",
                  bg="#142B4A", fg="#D8E5F4", activebackground="#0B4EA2", activeforeground="white",
                  font=("Segoe UI", 10), padx=24, pady=11).pack(fill="x")

    content = tk.Frame(body, bg="#F4F7FB")
    content.pack(side="left", fill="both", expand=True, padx=28, pady=24)
    content_title = tk.Label(content, font=("Segoe UI", 23, "bold"), fg="#17365F", bg="#F4F7FB")
    content_title.pack(anchor="w", pady=(0, 3))
    content_frame = tk.Frame(content, bg="#F4F7FB")
    content_frame.pack(fill="both", expand=True)
    render_dashboard()
    root.mainloop()
