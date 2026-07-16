"""Deterministic analysis of the adversarial design-review panel ledger.

The extension is the stochastic half: it draws samples. This package is the
deterministic half: it counts them, gates them, and refuses to pool the ones that are
not comparable. Nothing in here calls a model.
"""

__all__ = ["records", "canon", "stats", "adjudicate", "verify_locus"]
