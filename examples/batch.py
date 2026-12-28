"""Turn a column of amounts into a column of sentences, with the CLI and as a library.

    PYTHONPATH=src python3 examples/batch.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from raqam import tafqeet

AMOUNTS = ["1", "2", "11", "2000", "0.25", "1234.75"]

print("as a library:")
for amount in AMOUNTS:
    print(f"  {amount:>9}  {tafqeet(amount, 'EGP').text}")

path = Path("/tmp/raqam-amounts.txt")
path.write_text("\n".join(AMOUNTS) + "\n", encoding="utf-8")

print("\nthrough the CLI:")
result = subprocess.run(
    [sys.executable, "-m", "raqam.cli", "--file", str(path)],
    capture_output=True,
    text=True,
    check=True,
)
for line in result.stdout.splitlines():
    print(f"  {line}")
