# FAQ

**What is tafqeet?**
Writing an amount in words, the way a cheque does: "فقط ألف ومئتان وخمسة وأربعون جنيهًا لا غير". Banks require it so a digit cannot be altered.

**Why not just use a number-to-words package?**
Most of them get the counted-noun forms wrong: they write "اثنان جنيه" for 2, or "ألفان جنيه" where a cheque needs "ألفا جنيه". Those are the cases this library exists for.

**Which currencies?**
EGP, SAR, AED, KWD, QAR, BHD, OMR, JOD, USD, EUR, GBP. `raqam currencies` lists them.

**How do I add a currency?**
Add a `Currency(...)` entry in `src/raqam/currencies.py` with the four forms of the unit and of the sub-unit. The tests iterate every currency, so a missing form fails immediately.

**Does it parse words back into numbers?**
No. Reading Arabic words into a number is a different problem (spelling variants, optional "و", dialect), and half-supporting it would be worse than not having it.

**What about decimals?**
`tafqeet()` takes the number of minor digits from the currency (2 for a pound, 3 for a dinar) and rounds half up. `--decimals` overrides it, `--no-minor` rounds to the whole unit.

**Is there a JavaScript version?**
This is the Python rewrite. The older Node package is replaced by this repository.

**Can I use it offline?**
Yes: standard library only, no network, no data files.
