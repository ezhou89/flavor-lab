"""CI data validation for flavor-lab (stdlib only, run from repo root).

1. Every *.json file in the repo parses as JSON.
2. Every *.jsonl file parses line-by-line as JSON.
3. Supplemental entity files (system/data/supplemental/*.json) satisfy the
   same rules the supplement build enforces at ingest time:
   - entity id >= 10001
   - layer_version present and identical across all supplemental files
   - every molecule carries a non-empty source_type + source_ref
     (derived entities instead carry derive_source_type/derive_source_ref)
   - every substitution carries a non-empty source_ref

Exit 0 = valid, 1 = violations listed. This is the fast, DB-free gate;
`flavor-system supplement` re-checks all of it against the native DB.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path.cwd()
SKIP_PARTS = {".git", ".venv", "node_modules", "__pycache__"}
errors: list[str] = []


def walk(suffix: str):
    for p in sorted(ROOT.rglob(f"*{suffix}")):
        if any(part in SKIP_PARTS for part in p.parts):
            continue
        yield p


# 1 + 2: JSON / JSONL validity
n_json = 0
for p in walk(".json"):
    n_json += 1
    try:
        json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        errors.append(f"{p.relative_to(ROOT)}: invalid JSON: {e}")

n_jsonl = 0
for p in walk(".jsonl"):
    n_jsonl += 1
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            json.loads(line)
        except Exception as e:  # noqa: BLE001
            errors.append(f"{p.relative_to(ROOT)}:{i}: invalid JSONL: {e}")

# 3: supplemental source-tag rules (mirrors flavor_system/supplement.py)
supp_dir = ROOT / "system" / "data" / "supplemental"
versions: set[str] = set()
if supp_dir.is_dir():
    for p in sorted(supp_dir.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if "layer_version" in d:
            versions.add(d["layer_version"])
        else:
            errors.append(f"{p.name}: missing layer_version")
        if p.name == "substitutions.json":
            for s in d.get("substitutions", []):
                if not s.get("source_ref"):
                    errors.append(
                        f"{p.name}: substitution {s.get('label')!r} missing source_ref")
            continue
        eid = d.get("id")
        if not isinstance(eid, int) or eid < 10001:
            errors.append(f"{p.name}: supplemental entity id must be >= 10001, got {eid!r}")
        if d.get("derive_from"):
            if not d.get("derive_source_ref"):
                errors.append(f"{p.name}: derived entity missing derive_source_ref")
            continue
        for m in d.get("molecules") or []:
            if not m.get("source_type") or not m.get("source_ref"):
                errors.append(
                    f"{p.name} CID {m.get('pubchem_id')}: missing source_type/source_ref")
    if len(versions) > 1:
        errors.append(f"inconsistent layer versions across supplemental files: {sorted(versions)}")

print(f"checked {n_json} JSON files, {n_jsonl} JSONL files, "
      f"supplemental layer versions: {sorted(versions) or 'none found'}")
if errors:
    print(f"VALIDATION FAILED — {len(errors)} problem(s):")
    for e in errors:
        print(f"  {e}")
    sys.exit(1)
print("VALIDATION PASS")
