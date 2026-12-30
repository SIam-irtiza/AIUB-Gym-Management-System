from utils import load_members, save_members, generate_member_id
from validation import validate_aiub_id, validate_email, validate_phone

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

photo_path = ""

aiub_entry = None
name_entry = None
phone_entry = None
email_entry = None
height_entry = None
weight_entry = None

category_box = None
department_box = None
slot_box = None

bmi_var = None
photo_label = None


def calculate_bmi():
    try:
        h = float(height_entry.get())
        w = float(weight_entry.get())

        if h <= 0:
            bmi_var.set("")
            return

        bmi = w / ((h / 100) ** 2)

        bmi_var.set(f"{bmi:.2f}")

    except:
        bmi_var.set("")

def browse_photo():
    global photo_path

    filename = filedialog.askopenfilename(
        title="Select Member Photo",
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )

    if filename:
        photo_path = filename
        photo_label.config(text=os.path.basename(filename), fg="green")
def clear_form():

    global photo_path

    photo_path = ""

    aiub_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)
    height_entry.delete(0, tk.END)
    weight_entry.delete(0, tk.END)

    category_box.set("")
    department_box.set("")
    slot_box.set("")

    bmi_var.set("")

    photo_label.config(
        text="No Photo Selected",
        fg="red"
    )
    aiub_entry.focus()

def submit():

    aiub_id = aiub_entry.get().strip()
    name = name_entry.get().strip()
    phone = phone_entry.get().strip()
    email = email_entry.get().strip()

    height = height_entry.get().strip()
    weight = weight_entry.get().strip()

    category = category_box.get()
    department = department_box.get()
    slot = slot_box.get()

    if (
        aiub_id == "" or
        name == "" or
        phone == "" or
        email == "" or
        height == "" or
        weight == "" or
        category == "" or
        department == "" or
        slot == ""
    ):

        messagebox.showerror(
            "Error",
            "Please fill all fields."
        )

        return

    if not validate_aiub_id(aiub_id):

        messagebox.showerror(
            "Error",
            "AIUB ID must be like 22-12345-1"
        )

        return

    if not validate_email(email):

        messagebox.showerror(
            "Error",
            "Invalid AIUB Email"
        )

        return

    if not validate_phone(phone):

        messagebox.showerror(
            "Error",
            "Phone must be 11 digits."
        )

        return

    try:

        height = float(height)
        weight = float(weight)

    except:

        messagebox.showerror(
            "Error",
            "Height and Weight must be numeric."
        )

        return

    members = load_members()

    for m in members:

        if m["aiub_id"] == aiub_id:

            messagebox.showerror(
                "Error",
                "This AIUB ID already exists."
            )

            return

    member = {

        "member_id": generate_member_id(),

        "aiub_id": aiub_id,

        "name": name,

        "phone": phone,

        "email": email,

        "category": category,

        "department": department,

        "height": height,

        "weight": weight,

        "bmi": bmi_var.get(),

        "slot": slot,

        "photo": photo_path

    }

    members.append(member)

    save_members(members)

    messagebox.showinfo(

        "Success",

        f"Registration Successful!\nMember ID: {member['member_id']}"

    )

    clear_form()



def open_register():

    global aiub_entry
    global name_entry
    global phone_entry
    global email_entry
    global height_entry
    global weight_entry

    global category_box
    global department_box
    global slot_box

    global bmi_var
    global photo_label

    win = tk.Toplevel()
    win.title("AIUB GYM | Member Registration")
    win.geometry("1080x760")
    win.configure(bg="#EEF4FB")

    style = ttk.Style(win)
    style.theme_use("clam")
    style.configure("Register.TCombobox", padding=8, font=("Segoe UI", 10))

    header = tk.Frame(win, bg="#0B4EA2", height=116)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 11, "bold"),
             bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=46, pady=(22, 0))
    tk.Label(header, text="Member Registration", font=("Segoe UI", 25, "bold"),
             bg="#0B4EA2", fg="white").pack(anchor="w", padx=46)

    body = tk.Frame(win, bg="#EEF4FB")
    body.pack(fill="both", expand=True, padx=46, pady=25)

    info = tk.Frame(body, bg="#163D70", width=248)
    info.pack(side="left", fill="y")
    info.pack_propagate(False)
    tk.Label(info, text="JOIN THE\nAIUB GYM", font=("Segoe UI", 20, "bold"),
             bg="#163D70", fg="white", justify="left").pack(anchor="w", padx=25, pady=(42, 14))
    tk.Label(info, text="Complete your profile to get\nstarted with a healthier routine.",
             font=("Segoe UI", 10), bg="#163D70", fg="#C9DBF5", justify="left").pack(anchor="w", padx=25)
    tk.Frame(info, bg="#4D82C3", height=1).pack(fill="x", padx=25, pady=28)
    tk.Label(info, text="✓  Personal information\n\n✓  Fitness profile\n\n✓  Preferred gym slot",
             font=("Segoe UI", 10), bg="#163D70", fg="white", justify="left").pack(anchor="w", padx=25)

    form = tk.Frame(body, bg="white", highlightbackground="#D9E3F0", highlightthickness=1)
    form.pack(side="left", fill="both", expand=True)
    form.grid_columnconfigure(0, weight=1, uniform="columns")
    form.grid_columnconfigure(1, weight=1, uniform="columns")

    tk.Label(form, text="Create member profile", font=("Segoe UI", 17, "bold"),
             bg="white", fg="#17365F").grid(row=0, column=0, columnspan=2, sticky="w", padx=32, pady=(22, 2))
    tk.Label(form, text="Fields marked * are required", font=("Segoe UI", 9),
             bg="white", fg="#75859A").grid(row=1, column=0, columnspan=2, sticky="w", padx=32, pady=(0, 15))

    def field_label(parent, text, row, column):
        tk.Label(parent, text=text, font=("Segoe UI", 10, "bold"), bg="white", fg="#36506E").grid(
            row=row, column=column, sticky="w", padx=32 if column == 0 else 12, pady=(7, 4))

    def form_entry(row, column, **kwargs):
        entry = tk.Entry(form, font=("Segoe UI", 11), relief="solid", bd=1, highlightthickness=1,
                         highlightbackground="#CBD8E6", highlightcolor="#0B4EA2", **kwargs)
        entry.grid(row=row, column=column, sticky="ew", padx=(32, 12) if column == 0 else (12, 32), pady=(0, 7), ipady=7)
        return entry

    field_label(form, "AIUB ID *", 2, 0)
    field_label(form, "Full name *", 2, 1)
    aiub_entry = form_entry(3, 0)
    name_entry = form_entry(3, 1)

    field_label(form, "Phone number *", 4, 0)
    field_label(form, "AIUB email *", 4, 1)
    phone_entry = form_entry(5, 0)
    email_entry = form_entry(5, 1)

    field_label(form, "Category *", 6, 0)
    field_label(form, "Department *", 6, 1)
    category_box = ttk.Combobox(form, state="readonly", style="Register.TCombobox",
                                values=["Student", "Faculty", "Official"])
    department_box = ttk.Combobox(form, state="readonly", style="Register.TCombobox",
                                  values=["CSE", "EEE", "COE", "BBA", "Architecture", "English", "Law"])
    category_box.grid(row=7, column=0, sticky="ew", padx=(32, 12), pady=(0, 7))
    department_box.grid(row=7, column=1, sticky="ew", padx=(12, 32), pady=(0, 7))

    field_label(form, "Height (cm) *", 8, 0)
    field_label(form, "Weight (kg) *", 8, 1)
    height_entry = form_entry(9, 0)
    weight_entry = form_entry(9, 1)
    height_entry.bind("<KeyRelease>", lambda e: calculate_bmi())
    weight_entry.bind("<KeyRelease>", lambda e: calculate_bmi())

    field_label(form, "BMI", 10, 0)
    field_label(form, "Preferred slot *", 10, 1)
    bmi_var = tk.StringVar()
    bmi_entry = form_entry(11, 0, textvariable=bmi_var, state="readonly", readonlybackground="#F2F7FC")
    slot_box = ttk.Combobox(form, state="readonly", style="Register.TCombobox",
                            values=["7:00 AM - 9:00 AM", "9:00 AM - 11:00 AM", "3:00 PM - 5:00 PM", "5:00 PM - 7:00 PM"])
    slot_box.grid(row=11, column=1, sticky="ew", padx=(12, 32), pady=(0, 7))

    photo_row = tk.Frame(form, bg="white")
    photo_row.grid(row=12, column=0, columnspan=2, sticky="ew", padx=32, pady=(8, 4))
    tk.Label(photo_row, text="Member photo", font=("Segoe UI", 10, "bold"), bg="white", fg="#36506E").pack(side="left")
    tk.Button(photo_row, text="Choose photo", command=browse_photo, cursor="hand2", relief="flat",
              bg="#E8F1FC", fg="#0B4EA2", font=("Segoe UI", 9, "bold"), padx=12, pady=6).pack(side="left", padx=16)
    photo_label = tk.Label(photo_row, text="No photo selected", bg="white", fg="#8A98A8", font=("Segoe UI", 9))
    photo_label.pack(side="left")

    actions = tk.Frame(form, bg="white")
    actions.grid(row=13, column=0, columnspan=2, sticky="ew", padx=32, pady=(12, 22))
    tk.Button(actions, text="REGISTER MEMBER", command=submit, cursor="hand2", relief="flat",
              bg="#0B4EA2", fg="white", activebackground="#083A7B", activeforeground="white",
              font=("Segoe UI", 10, "bold"), padx=18, pady=10).pack(side="left")
    tk.Button(actions, text="Clear form", command=clear_form, cursor="hand2", relief="flat",
              bg="#EAF0F7", fg="#36506E", font=("Segoe UI", 10, "bold"), padx=18, pady=10).pack(side="left", padx=10)
    tk.Button(actions, text="Close", command=win.destroy, cursor="hand2", relief="flat",
              bg="white", fg="#65768A", font=("Segoe UI", 10), padx=12, pady=10).pack(side="right")

    win.grab_set()
    win.focus_force()

    aiub_entry.focus()

    win.bind("<Return>", lambda event: submit())

    win.bind("<Escape>", lambda event: win.destroy())

    win.resizable(False, False)

    win.transient()

    win.grab_set()

    win.protocol("WM_DELETE_WINDOW", win.destroy)
    win.wait_window()
