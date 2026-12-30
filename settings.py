import json
import os
import tkinter as tk
from tkinter import messagebox

from utils import BASE_DIR


SETTINGS_FILE = os.path.join(BASE_DIR, "data", "settings.json")
DEFAULT_SETTINGS = {
    "gym_name": "AIUB GYM",
    "monthly_fee": 300,
    "slot_capacity": 30,
}


def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)
    except (OSError, ValueError):
        return DEFAULT_SETTINGS.copy()
    return {**DEFAULT_SETTINGS, **saved}


def save_settings(settings):
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


def get_gym_name():
    return str(load_settings().get("gym_name") or DEFAULT_SETTINGS["gym_name"])


def open_settings():
    saved = load_settings()
    window = tk.Toplevel()
    window.title("AIUB GYM | Settings")
    window.geometry("720x560")
    window.configure(bg="#F4F7FB")

    header = tk.Frame(window, bg="#0B4EA2", height=108)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text="AIUB GYM", font=("Segoe UI", 10, "bold"), bg="#0B4EA2", fg="#BFD8FF").pack(anchor="w", padx=32, pady=(18, 0))
    tk.Label(header, text="System Settings", font=("Segoe UI", 23, "bold"), bg="#0B4EA2", fg="white").pack(anchor="w", padx=32)

    card = tk.Frame(window, bg="white", highlightbackground="#DCE6F1", highlightthickness=1)
    card.pack(fill="both", expand=True, padx=32, pady=24)
    tk.Label(card, text="Gym configuration", font=("Segoe UI", 15, "bold"), bg="white", fg="#17365F").pack(anchor="w", padx=24, pady=(22, 3))
    tk.Label(card, text="These settings are used for new payment records and gym-slot management.",
             font=("Segoe UI", 9), bg="white", fg="#75859A").pack(anchor="w", padx=24, pady=(0, 18))

    content = tk.Frame(card, bg="white")
    content.pack(fill="x", padx=24)
    gym_name_var = tk.StringVar(value=str(saved["gym_name"]))
    fee_var = tk.StringVar(value=str(saved["monthly_fee"]))
    capacity_var = tk.StringVar(value=str(saved["slot_capacity"]))

    def field(row, label, variable, hint):
        tk.Label(content, text=label, font=("Segoe UI", 10, "bold"), bg="white", fg="#39546F").grid(row=row, column=0, sticky="w", pady=(0, 4))
        tk.Entry(content, textvariable=variable, font=("Segoe UI", 11), width=34, relief="solid", bd=1).grid(row=row + 1, column=0, sticky="w", ipady=7)
        tk.Label(content, text=hint, font=("Segoe UI", 8), bg="white", fg="#8290A1").grid(row=row + 2, column=0, sticky="w", pady=(3, 15))

    field(0, "Gym name", gym_name_var, "Shown as the name of your gym in future modules.")
    field(3, "Default monthly fee (Tk)", fee_var, "Pre-filled when recording a new monthly payment.")
    field(6, "Maximum members per slot", capacity_var, "New slot assignments are blocked after this number.")

    def save():
        gym_name = gym_name_var.get().strip()
        try:
            monthly_fee = float(fee_var.get().strip())
            slot_capacity = int(capacity_var.get().strip())
        except ValueError:
            messagebox.showerror("Invalid settings", "Monthly fee and slot capacity must be numeric.", parent=window)
            return
        if not gym_name or monthly_fee <= 0 or slot_capacity <= 0:
            messagebox.showerror("Invalid settings", "Enter a gym name and positive values for fee and capacity.", parent=window)
            return
        try:
            save_settings({"gym_name": gym_name, "monthly_fee": monthly_fee, "slot_capacity": slot_capacity})
        except OSError:
            messagebox.showerror("Error", "Settings could not be saved.", parent=window)
            return
        messagebox.showinfo("Saved", "Settings saved. Open Payment or Gym Slots again to apply the latest values.", parent=window)

    actions = tk.Frame(card, bg="white")
    actions.pack(fill="x", padx=24, pady=(4, 22))
    tk.Button(actions, text="Save settings", command=save, cursor="hand2", relief="flat", bg="#0B4EA2", fg="white",
              activebackground="#083A7B", activeforeground="white", font=("Segoe UI", 10, "bold"), padx=17, pady=9).pack(side="left")
    tk.Button(actions, text="Close", command=window.destroy, cursor="hand2", relief="flat", bg="#E6EFF9", fg="#28557F",
              font=("Segoe UI", 10, "bold"), padx=17, pady=9).pack(side="left", padx=8)

    def reset_defaults():
        if not messagebox.askyesno("Reset settings", "Reset all settings to their default values?", parent=window):
            return
        gym_name_var.set(DEFAULT_SETTINGS["gym_name"])
        fee_var.set(str(DEFAULT_SETTINGS["monthly_fee"]))
        capacity_var.set(str(DEFAULT_SETTINGS["slot_capacity"]))

    tk.Button(actions, text="Reset defaults", command=reset_defaults, cursor="hand2", relief="flat", bg="white", fg="#A25151",
              activebackground="#FCE8E8", activeforeground="#A25151", font=("Segoe UI", 10, "bold"), padx=10, pady=9).pack(side="right")
