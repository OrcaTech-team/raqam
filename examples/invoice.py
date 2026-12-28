"""Write the words for the lines of an invoice.

    PYTHONPATH=src python3 examples/invoice.py
"""

from __future__ import annotations

from raqam import tafqeet

LINES = [
    ("استشارة أمنية", "15000.00", "EGP"),
    ("استضافة سنوية", "1234.75", "EGP"),
    ("ترخيص أدوات", "899.99", "USD"),
    ("اشتراك دعم", "12.345", "KWD"),
]

for description, amount, currency in LINES:
    result = tafqeet(amount, currency)
    print(f"{description:<20} {amount:>10} {currency}  →  {result.text}")
