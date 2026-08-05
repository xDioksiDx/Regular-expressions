import csv
import re
from pprint import pprint

SOURCE = "phonebook_raw.csv"
RESULT = "phonebook.csv"

PHONE_PATTERN = re.compile(
    r"""
    (?:\+7|8)              
    \s*\(?(\d{3})\)?       
    [\s-]*(\d{3})          
    [\s-]*(\d{2})          
    [\s-]*(\d{2})          
    (?:                    
        \s*(?:,)?\s*       
        (?:\(\s*)?         
        доб\.?\s*          
        (\d+)              
        \s*\)?             
    )?
    """,
    re.VERBOSE | re.IGNORECASE
)

def normalize_fio(contact: list[str]) -> list[str]:
    fio_parts = " ".join(contact[:3]).split()
    fio_parts += ["", "", ""]
    contact[0], contact[1], contact[2] = fio_parts[0], fio_parts[1], fio_parts[2]
    return contact

def normalize_phone(phone: str) -> str:
    phone = (phone or "").strip()
    if not phone:
        return ""

    m = PHONE_PATTERN.search(phone)
    if not m:
        return phone

    code, p1, p2, p3, ext = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    result = f"+7({code}){p1}-{p2}-{p3}"
    if ext:
        result += f" доб.{ext}"
    return result

def merge_contacts(contacts: list[list[str]]) -> list[list[str]]:
    merged = {}

    for c in contacts:
        while len(c) < 7:
            c.append("")

        key = (c[0], c[1], c[2])

        if key not in merged:
            merged[key] = c
        else:
            base = merged[key]
            for i in range(3, 7):
                if base[i] == "" and c[i] != "":
                    base[i] = c[i]

            for i in range(0, 3):
                if base[i] == "" and c[i] != "":
                    base[i] = c[i]

    return list(merged.values())

def main():
    with open(SOURCE, encoding="utf-8", newline="") as f:
        rows = csv.reader(f, delimiter=",")
        contacts_list = list(rows)

    pprint(contacts_list[:5])

    header = contacts_list[0]
    data = contacts_list[1:]

    normalized = []
    for c in data:
        while len(c) < 7:
            c.append("")
        c = normalize_fio(c)
        c[5] = normalize_phone(c[5])
        normalized.append(c)

    merged = merge_contacts(normalized)

    with open(RESULT, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",")
        writer.writerow(header)
        writer.writerows(merged)

    print(f"Готово. Записано: {RESULT}. Строк (без заголовка): {len(merged)}")

if __name__ == "__main__":
    main()