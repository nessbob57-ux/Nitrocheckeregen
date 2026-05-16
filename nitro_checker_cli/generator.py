import random
import string
import os
from datetime import datetime


CHARSET = string.ascii_letters + string.digits


def generate_code(length: int = 24) -> str:
    return "".join(random.choices(CHARSET, k=length))


def generate_codes(count: int = 50, length: int = 24) -> list[str]:
    return [generate_code(length) for _ in range(count)]


def save_codes_to_file(codes: list[str], directory: str = "generated") -> str:
    os.makedirs(directory, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"generated_codes_{timestamp}.txt"
    filepath = os.path.join(directory, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        for code in codes:
            f.write(code + "\n")
    return filepath


def load_codes_from_file(filepath: str) -> list[str]:
    with open(filepath, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]
