import re

def validate_aiub_id(aiub_id):
    return re.match(r'^\d{2}-\d{5}-\d$', aiub_id)

def validate_email(email):
    return re.match(r'^\d{2}-\d{5}-\d@student\.aiub\.edu$', email)

def validate_phone(phone):
    return phone.isdigit() and len(phone) == 11