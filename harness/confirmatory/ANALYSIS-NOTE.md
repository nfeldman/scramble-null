# Confirmatory analysis implementation note

Recorded 2026-07-31 after the confirmatory analysis.

`analyze_confirmatory.py` and `PREREGISTRATION.md` describe the secondary within-model
sign-flip test as “exact.” The implementation draws 50,000 random sign assignments with a
fixed seed:

```python
signs = rng.integers(0, 2, size=(PERM_B, len(d))) * 2 - 1
```

It is therefore a Monte Carlo sign-flip randomization test, not exact enumeration. The primary
model-label permutation test is also Monte Carlo, as registered.

The frozen script has not been changed. The distinction affects the method label and the
simulation error of the reported secondary p-values; it does not change the registered
primary result or its interpretation.

The script also labels the scramble arm “incoherent.” The construction guarantees reassigned
target–mechanism pairings, not that every graft or every resulting pool is incoherent.
Publication text should use “scrambled” unless independent rating establishes incoherence.
