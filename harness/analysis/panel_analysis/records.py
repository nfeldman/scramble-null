"""Loading the append-only cell ledger."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator


@dataclass(frozen=True)
class Cell:
    seat: str
    seat_kind: str
    model_family: str
    replicate: int
    content_key: str
    ok: bool
    parsed: Any
    raw: dict

    @property
    def key(self) -> tuple[str, str, int]:
        return (self.seat, self.model_family, self.replicate)

    def objections(self) -> list[dict]:
        if not self.ok or not isinstance(self.parsed, dict):
            return []
        objs = self.parsed.get("objections")
        return objs if isinstance(objs, list) else []


def load(path: str | Path) -> list[Cell]:
    """Read cells.jsonl. Every row, including failures — a failure rate is data."""
    rows: list[Cell] = []
    for i, line in enumerate(Path(path).read_text().splitlines(), start=1):
        if not line.strip():
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError as e:
            raise ValueError(f"{path}:{i} is not valid JSON: {e}") from e
        rows.append(
            Cell(
                seat=d["seat"],
                seat_kind=d.get("seat_kind", ""),
                model_family=d["model_family"],
                replicate=d["replicate"],
                content_key=d["content_key"],
                ok=bool(d["ok"]),
                parsed=d.get("parsed"),
                raw=d,
            )
        )
    return rows


def content_keys(cells: list[Cell]) -> set[str]:
    return {c.content_key for c in cells}


def require_poolable(cells: list[Cell]) -> str:
    """Refuse to pool cells produced from different inputs. Returns the shared doc_sha.

    Two things must hold for a panel ledger to be poolable, and they are NOT the same as
    'one content_key'. content_key bundles each seat's own prompt, so the six panelist
    seats legitimately carry six different content_keys — that is by design, not drift.
    The real requirements are:

      1. ONE study document across all cells (one doc_sha). Different documents = a
         different experiment; pooling them is meaningless.
      2. A STABLE prompt within each seat (one prompt_sha per seat). A prompt edit
         mid-run silently turns one seat's replicate series into two series of different
         things, and pooling across the edit reports a prompt-sensitivity effect as
         sampling noise.

    (An earlier version checked one-content-key globally, which wrongly rejected every
    real multi-seat ledger — the fixture hid it by hardcoding a single content_key.)
    """
    ok = [c for c in cells if c.ok]
    docs = {c.raw.get("doc_sha") for c in ok}
    if len(docs) > 1:
        raise ValueError(
            f"ledger spans {len(docs)} study-document versions (doc_sha {sorted(docs)}). "
            f"These reviewed different documents and are not replicates of each other. "
            f"Analyse one document at a time."
        )
    per_seat: dict[str, set] = {}
    for c in ok:
        per_seat.setdefault(c.seat, set()).add(c.raw.get("prompt_sha"))
    drifted = {s: v for s, v in per_seat.items() if len(v) > 1}
    if drifted:
        raise ValueError(
            f"these seats have more than one prompt version in the ledger "
            f"({ {s: sorted(v) for s, v in drifted.items()} }). The seat prompt was edited "
            f"mid-run; its replicates are not comparable. Re-run those seats into a fresh outputDir."
        )
    return next(iter(docs), "")


# Back-compat alias; the old name checked the wrong thing.
require_single_content_key = require_poolable


def iter_objections(cells: list[Cell]) -> Iterator[tuple[Cell, dict]]:
    for c in cells:
        for o in c.objections():
            yield c, o
