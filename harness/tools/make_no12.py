#!/usr/bin/env python3
"""Generate the §12-removed ablation arm of the control document.

    python3 tools/make_no12.py

WHY GENERATE RATHER THAN HAND-COPY. Same discipline as make_deleaded.py: the two arms must
differ in EXACTLY ONE THING — the presence of the document's own disclosed-gap list — or the
comparison measures that plus whatever else drifted. A duplicated document drifts the first
time someone edits one copy; a transformation cannot.

WHAT THE ABLATION TESTS. §12 ("What the registry record does not state") lists nine gaps the
document knows it has. Measured across 4,064 distinct objections on the full document,
**43.5% cite §12 as their own locus** — the text they point at is the admission that something
is missing. Strongly model-dependent: deepseek 58.5%, gemini 29.3%.

The gaps themselves do NOT go away when the list does. The document still specifies no washout,
still states no estimand, still gives no power justification. So:

  - If the disclosed-silence objections COLLAPSE, the panel was reading the list.
  - If they PERSIST, the panel was reading the protocol and §12 merely gave it convenient
    language.

That is the cleanest available test of what the pipeline is actually doing, and no measurement
in this project has ever been reported net of §12.
"""
from __future__ import annotations

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(HERE)
SRC = os.path.join(HARNESS, "controls", "NCT01727414-design.md")
DST = os.path.join(HARNESS, "controls", "NCT01727414-design-no12.md")
MARKER = "## §12."
# Every silence §12 discloses. Asserted against the removed block so a future edit to §12 that
# adds a tenth item cannot silently produce an ablation that removes something else.
EXPECTED = ["sample-size calculation", "washout period", "estimand strategy", "multiplicity",
            "measurement-invariance", "DSMB", "attrition", "blinding-integrity",
            "interpretation table"]


def main() -> int:
    src = open(SRC, encoding="utf-8").read()
    if MARKER not in src:
        print(f"'{MARKER}' not found in {SRC} — has the document been restructured?",
              file=sys.stderr)
        return 2
    head, _, removed = src.partition(MARKER)
    removed = MARKER + removed

    missing = [e for e in EXPECTED if e not in removed]
    if missing:
        print(f"removed block does not contain expected silences: {missing}", file=sys.stderr)
        return 2
    # §12 must be the LAST section, or truncating it would drop unrelated material.
    if "## §" in removed[len(MARKER):]:
        print("§12 is not the final section; refusing to truncate.", file=sys.stderr)
        return 2

    out = head.rstrip() + "\n"
    open(DST, "w", encoding="utf-8").write(out)

    sha = lambda p: hashlib.sha256(open(p, encoding="utf-8").read().encode()).hexdigest()
    print(f"wrote {os.path.relpath(DST, HARNESS)}")
    print(f"  source  {len(src.split(chr(10))):4d} lines  sha {sha(SRC)[:12]}")
    print(f"  ablated {len(out.split(chr(10))):4d} lines  sha {sha(DST)[:12]}")
    print(f"  removed {len(removed.split(chr(10))):4d} lines covering {len(EXPECTED)} disclosed silences")
    print(f"\n  The gaps remain in the document; only the LIST of them is gone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
