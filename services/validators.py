import re


def is_valid_phone(phone: str) -> bool:
    phone = phone.strip().replace(" ", "").replace("-", "")

    pattern = r"^\+?\d{9,15}$"

    return re.match(pattern, phone) is not None