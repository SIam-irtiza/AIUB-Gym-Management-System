# AIUB Gym Management System

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white) ![Tkinter](https://img.shields.io/badge/GUI-Tkinter-0B4EA2?style=for-the-badge) ![JSON](https://img.shields.io/badge/Storage-JSON-222222?style=for-the-badge&logo=json) ![Status](https://img.shields.io/badge/Project-Academic-198754?style=for-the-badge)

A modular Python desktop application for managing gym operations, developed as an academic software project. It brings member records, attendance, equipment, trainers, fee tracking and reports together in a Tkinter interface.

## Features

| Module | Functionality |
| :--- | :--- |
| Dashboard | Member totals, daily attendance, monthly income and pending payments |
| Member management | Register, search, view, update and delete members; BMI calculation and CSV export |
| Attendance | Member check-in and check-out, attendance history |
| Gym slots | View slot assignments and manage capacity |
| Payments | Monthly fee records, payment status, income chart, PDF receipts and CSV export |
| Trainers | Maintain trainer profiles, specialities and status |
| Equipment | Maintain equipment inventory and condition |
| Reports | Monthly attendance and payment summaries, CSV export |
| Settings | Configure gym name, default fee and slot capacity |

## Technology stack

- Python 3
- Tkinter and ttk for the desktop GUI
- JSON for local file-based persistence
- Pillow for member photos
- NumPy and Matplotlib for payment charts
- ReportLab for PDF receipts

## Getting started

Prerequisites: Python 3 with Tkinter support and a desktop environment.

```bash
git clone https://github.com/SIam-irtiza/AIUB-Gym-Management-System.git
cd AIUB-Gym-Management-System
python -m pip install -r requirements.txt
python main.py
```

The existing login is intended for local demonstration only. See the source in `login.py` for the demo credentials. Do not use this implementation as a production authentication system.

## Project structure

```text
AIUB-Gym-Management-System/
├── assets/           # Application logo
├── main.py           # Entry point
├── splash.py         # Startup screen
├── login.py          # Admin login
├── dashboard.py      # Dashboard and navigation
├── register.py       # Member registration
├── members.py        # Member management
├── attendance.py     # Attendance tracking
├── gym_slots.py      # Gym slot management
├── trainers.py       # Trainer management
├── equipment.py      # Equipment inventory
├── payment.py        # Membership payments
├── reports.py        # Reports and analytics
├── settings.py       # Application settings
├── config.py         # Shared configuration
├── utils.py          # Local storage helpers
├── validation.py     # Input validation
└── requirements.txt  # Python dependencies
```

The application creates its local `data/` JSON files as needed. Personal records, generated reports, bytecode caches and screenshots are not distributed in this repository.

## Author

**Johayer Irtiza Bhuiyan** — CSE Undergraduate, AIUB

[GitHub](https://github.com/SIam-irtiza) · [LinkedIn](https://www.linkedin.com/in/johayer-irtiza-161112252/) · [Portfolio](https://johayer-irtiza-portfolio.foggychameleon16.chatgpt.site)
