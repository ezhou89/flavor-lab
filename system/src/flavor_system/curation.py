"""Curation as training signal.

Records are Eugene's EXPLICIT keep/kill decisions only — nothing else is
tracked (no preference tracking of anything else, per scope). Each record is
one decision with its source. The preference layer never touches molecule
counts; it only re-ranks recommendation lists.

Weighting (see design doc §3):
  - keep: +1 endorsement. Breaks exact ties in favour of kept items; kept
    items are never demoted below unreviewed items with equal chemistry.
    Taste never overrides chemistry — a keep cannot overtake a pairing with
    a higher shared count.
  - kill: -1 and EXCLUDED from recommendation lists. A killed pairing is also
    a negative eval case: the graph must not surface it in top-N.
  - score used for ranking: shared_count (chemistry) first; endorsements
    only break ties. Kills override everything (exclusion).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CURATION_PATH = ROOT / "data" / "curation.jsonl"


def load_curation() -> list[dict]:
    if not CURATION_PATH.exists():
        return []
    return [json.loads(line) for line in CURATION_PATH.read_text().splitlines()
            if line.strip()]


def decisions_for(a: str, b: str) -> list[dict]:
    """All curation decisions for a pair, order-insensitive on names."""
    key = frozenset((a.strip().lower(), b.strip().lower()))
    return [r for r in load_curation()
            if frozenset((r["item_a"].lower(), r["item_b"].lower())) == key]


def apply_curation(ranked: list[dict]) -> list[dict]:
    """Re-rank a list of {'a','b','shared'} dicts by the preference layer.

    Kills are removed; keeps break exact ties only (a keep can never overtake
    a pairing with a higher shared count). Returns the new list with a
    'curation' field on touched items.
    """
    out = []
    for item in ranked:
        decs = decisions_for(item["a"], item["b"])
        if any(d["decision"] == "kill" for d in decs):
            continue
        item = dict(item)
        keeps = sum(1 for d in decs if d["decision"] == "keep")
        if keeps:
            item["curation"] = f"keep x{keeps}"
            item["_boost"] = keeps * 2  # +2 shared-equivalent per keep, capped below
        else:
            item["_boost"] = 0
        out.append(item)
    # Stable sort by (shared + boost), but a boost may never overtake an item
    # whose raw shared count is >10% higher. Enforce by sorting on shared
    # first, then boost as a tiebreak within the band.
    out.sort(key=lambda i: (i["shared"], i["_boost"]), reverse=True)
    for item in out:
        item.pop("_boost", None)
    return out
