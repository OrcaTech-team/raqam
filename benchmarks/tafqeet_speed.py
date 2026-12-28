#!/usr/bin/env python3
"""How fast is tafqeet, and does it stay correct at scale?

Run: PYTHONPATH=src python3 benchmarks/tafqeet_speed.py
"""

from __future__ import annotations

import random
import time
from decimal import Decimal

from raqam import currency_codes, tafqeet

SAMPLES = 20_000
ROUNDS = 5


def main() -> None:
    rng = random.Random(2026)
    amounts = [Decimal(rng.randrange(0, 100_000_000)) / Decimal(100) for _ in range(SAMPLES)]
    codes = currency_codes()

    # Warm up, so the number is steady state and not the first call.
    for amount, code in zip(amounts[:100], codes * 10, strict=False):
        tafqeet(amount, code)

    best = float("inf")
    for _ in range(ROUNDS):
        started = time.perf_counter()
        for index, amount in enumerate(amounts):
            tafqeet(amount, codes[index % len(codes)])
        elapsed = time.perf_counter() - started
        best = min(best, elapsed)

    per_call = best / SAMPLES
    print(f"amounts      : {SAMPLES} per round, {ROUNDS} rounds, best round kept")
    print(f"total        : {best * 1000:.1f} ms for {SAMPLES} amounts")
    print(f"per call     : {per_call * 1_000_000:.1f} µs")
    print(f"throughput   : {1 / per_call:,.0f} amounts per second")

    # A spot check that the fast path did not change the answer.
    assert tafqeet("1234.75", "EGP").text == "فقط ألف ومئتان وأربعة وثلاثون جنيهًا وخمسة وسبعون قرشًا لا غير"
    print("spot check   : ok")


if __name__ == "__main__":
    main()
