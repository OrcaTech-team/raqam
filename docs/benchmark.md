# Benchmark

Reproduce with:

```bash
PYTHONPATH=src python3 benchmarks/tafqeet_speed.py
```

20,000 random amounts between 0 and 1,000,000.00, cycled across all eleven
currencies, five rounds, best round kept, after a warm-up.

```
amounts      : 20000 per round, 5 rounds, best round kept
total        : 89.7 ms for 20000 amounts
per call     : 4.5 µs
throughput   : 222,991 amounts per second
spot check   : ok
```

Measured on this machine with CPython 3.10, single core. 4.5 µs per amount means
an invoice run of 100,000 lines spends under half a second writing the words, so
the cost of correctness here is not something a billing job will notice.

The script ends with a spot check of a known sentence, so a speed change that
broke the grammar cannot pass as a performance win.
