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


def require_single_content_key(cells: list[Cell]) -> str:
    """Refuse to pool cells produced from different inputs.

    Two replicates are replicates only if they saw the same study document and the
    same seat prompt. A prompt edit mid-experiment silently turns a replicate series
    into two series of a different thing, and pooling them across the edit is how a
    prompt-sensitivity effect gets reported as sampling noise. The content key makes
    that mistake loud instead of invisible.
    """
    keys = content_keys([c for c in cells if c.ok])
    if len(keys) > 1:
        raise ValueError(
            f"ledger contains {len(keys)} distinct content keys: {sorted(keys)}. "
            f"These rows came from different study-document or prompt versions and are "
            f"not replicates of each other. Filter to one key before analysing."
        )
    return next(iter(keys), "")


def iter_objections(cells: list[Cell]) -> Iterator[tuple[Cell, dict]]:
    for c in cells:
        for o in c.objections():
            yield c, o
