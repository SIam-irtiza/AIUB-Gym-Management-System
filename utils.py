import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEMBER_FILE = os.path.join(BASE_DIR, "data", "members.json")


def load_members():

    if not os.path.exists(MEMBER_FILE):
        os.makedirs(os.path.dirname(MEMBER_FILE), exist_ok=True)
        with open(MEMBER_FILE, "w") as f:
            json.dump([], f)

    with open(MEMBER_FILE, "r") as f:
        return json.load(f)


def save_members(data):

    with open(MEMBER_FILE, "w") as f:
        json.dump(data, f, indent=4)


def generate_member_id():

    members = load_members()

    return f"GM{len(members)+1:04d}"
