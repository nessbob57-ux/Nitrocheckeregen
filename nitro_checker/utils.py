import os
from datetime import datetime


def save_valid_codes(codes: list[str], directory: str = "results") -> str:
    os.makedirs(directory, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"valid_codes_{timestamp}.txt"
    filepath = os.path.join(directory, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        for code in codes:
            f.write(code + "\n")
    return filepath


def get_timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")


def format_log_entry(message: str, icon: str = "ℹ️") -> str:
    return f"[{get_timestamp()}] {icon} {message}"
