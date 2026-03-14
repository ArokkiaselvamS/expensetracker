import sys
import os

# Add current directory to path so we can import extractor
sys.path.append(os.getcwd())

from extractor import extract_total, extract_date, extract_purpose, extract_line_items

sample_text = """Carpenter
——__—.
°
Invoice Fa wooowork
Bill to
Mo ta mo coe fue
No. | Item Description Rate Qty. Total
Payment info
Account sont, erat Bey
Account Name Vteettnar Wet
Bank Oetadls seta Meas $180.00
Terms & Condition
20! 236 $5678 yourachsite com
Wood St lA. NYC comparyciemail com"""

print("--- Testing Extraction ---")
total = extract_total(sample_text)
date = extract_date(sample_text)

lines = [l.strip() for l in sample_text.split("\n") if l.strip()]
items = extract_line_items(lines)
purpose = extract_purpose(sample_text, items)

print(f"Extracted Total: {total}")
print(f"Extracted Date: {date}")
print(f"Extracted Purpose: {purpose}")

# Manual check of regex matches
import re
from extractor import parse_amount

print("\n--- Manual Currency Pattern Check ---")
currency_pattern = r"(?:[£$€₹]|(?:USD|EUR|GBP|INR)\s*)\s*([\d,]+\.?\d{1,2})"
matches = list(re.finditer(currency_pattern, sample_text, re.IGNORECASE))
print(f"Currency Matches: {[{'match': m.group(), 'value': m.group(1)} for m in matches]}")

print("\n--- Manual Standalone Pattern Check ---")
lines = sample_text.split('\n')
for i, line in enumerate(lines):
    m = re.search(r"([\d,]+\.?\d{1,2})\s*$", line.strip())
    if m:
        val = m.group(1)
        parsed = parse_amount(val)
        print(f"Line {i}: '{line.strip()}' -> match '{val}' -> parsed {parsed}")
