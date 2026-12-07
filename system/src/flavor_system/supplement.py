"""Supplemental layer: versioned, source-tagged entities beyond FlavorDB-native.

JSON sources in data/supplemental/*.json -> data/supplemental.sqlite.
The native flavordb.sqlite is NEVER written by this module.

Tagging taxonomy (source_type):
  sourced      molecule measured in the food by GC-MS/GC-O-MS or listed in FooDB
  substituted  a whole native entity standing in for a missing ingredient
  derived      molecule set computed from native entities (oil-blend union)
  composition  molecule set from label/regulatory composition, not aroma data

Build enforces: every link has source_type + source_ref; every intensity row
has a source; layer versions are consistent. Then it runs the native-only
regression gate — a gate failure rejects the build.
"""
import json
import sqlite3
from pathlib import Path

from . import regression as regression_mod

ROOT = Path(__file__).resolve().parents[2]
SUPP_DIR = ROOT / "data" / "supplemental"
SUPP_DB = ROOT / "data" / "supplemental.sqlite"
NATIVE_DB = ROOT / "data" / "flavordb.sqlite"

SCHEMA = """
CREATE TABLE entities (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    alias TEXT,
    category TEXT,
    category_readable TEXT,
    layer_version TEXT NOT NULL,
    source_note TEXT
);
CREATE TABLE entity_molecules (
    entity_id INTEGER NOT NULL,
    pubchem_id INTEGER NOT NULL,
    source_type TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    PRIMARY KEY (entity_id, pubchem_id)
);
CREATE TABLE molecules (
    pubchem_id INTEGER PRIMARY KEY,
    common_name TEXT,
    iupac_name TEXT,
    formula TEXT,
    inchikey TEXT
);
CREATE TABLE intensity (
    entity_id INTEGER NOT NULL,
    pubchem_id INTEGER,
    metric TEXT NOT NULL,
    value_min REAL,
    value_max REAL,
    unit TEXT,
    source_type TEXT NOT NULL,
    source_ref TEXT NOT NULL
);
CREATE TABLE substitutions (
    label TEXT PRIMARY KEY,
    aliases TEXT,
    resolved_entity_id INTEGER NOT NULL,
    resolved_name TEXT NOT NULL,
    kind TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    layer_version TEXT NOT NULL
);
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE INDEX idx_em_entity ON entity_molecules(entity_id);
CREATE INDEX idx_em_mol ON entity_molecules(pubchem_id);
"""


def _native_cids() -> set[int]:
    con = sqlite3.connect(NATIVE_DB)
    cids = {r[0] for r in con.execute("SELECT pubchem_id FROM molecules")}
    con.close()
    return cids


def _native_molecule_set(entity_id: int) -> set[int]:
    con = sqlite3.connect(NATIVE_DB)
    s = {r[0] for r in con.execute(
        "SELECT pubchem_id FROM entity_molecules WHERE entity_id=?", (entity_id,))}
    con.close()
    return s


def build() -> dict:
    if SUPP_DB.exists():
        SUPP_DB.unlink()
    con = sqlite3.connect(SUPP_DB)
    cur = con.cursor()
    cur.executescript(SCHEMA)
    native_cids = _native_cids()

    stats = {"entities": 0, "links": 0, "new_molecules": 0,
             "intensity_rows": 0, "substitutions": 0}
    versions: set[str] = set()
    intensity_molecules: set[int] = set()
    total_molecules: set[int] = set()
    derived_entities: set[int] = set()

    for path in sorted(SUPP_DIR.glob("*.json")):
        if path.name == "substitutions.json":
            continue
        d = json.loads(path.read_text())
        versions.add(d["layer_version"])
        eid = d["id"]
        if eid < 10001:
            raise SystemExit(f"{path.name}: supplemental entity id must be >= 10001")
        cur.execute(
            "INSERT INTO entities VALUES (?,?,?,?,?,?,?)",
            (eid, d["name"], d.get("alias") or "", d.get("category") or "",
             d.get("category_readable") or "", d["layer_version"],
             d.get("source_note") or ""),
        )
        stats["entities"] += 1

        molecules = list(d.get("molecules") or [])
        # Derived entities: molecule set computed from native entities at build.
        if d.get("derive_from"):
            derived_entities.add(eid)
            union: set[int] = set()
            for src_id in d["derive_from"]:
                union |= _native_molecule_set(src_id)
            molecules = [
                {"pubchem_id": cid,
                 "source_type": d.get("derive_source_type", "derived"),
                 "source_ref": d.get("derive_source_ref", "")}
                for cid in sorted(union)
            ]
        for m in molecules:
            cid = m["pubchem_id"]
            stype = m.get("source_type")
            sref = m.get("source_ref")
            if not stype or not sref:
                raise SystemExit(
                    f"{path.name} CID {cid}: missing source_type/source_ref — untagged links are rejected")
            cur.execute(
                "INSERT OR IGNORE INTO entity_molecules VALUES (?,?,?,?)",
                (eid, cid, stype, sref),
            )
            stats["links"] += cur.rowcount
            total_molecules.add(cid)
            if cid not in native_cids and m.get("common_name"):
                cur.execute(
                    "INSERT OR IGNORE INTO molecules VALUES (?,?,?,?,?)",
                    (cid, m.get("common_name") or "", m.get("iupac_name") or "",
                     m.get("formula") or "", m.get("inchikey") or ""),
                )
                stats["new_molecules"] += cur.rowcount
            # Intensity rows: per-molecule OAV / relative-sweetness.
            if m.get("oav_min") is not None and m.get("oav_max") is not None:
                cur.execute(
                    "INSERT INTO intensity VALUES (?,?,?,?,?,?,?,?)",
                    (eid, cid, "OAV", m["oav_min"], m["oav_max"], "odor activity value",
                     stype, sref),
                )
                stats["intensity_rows"] += 1
                intensity_molecules.add(cid)
            if m.get("rel_sweet_min") is not None:
                cur.execute(
                    "INSERT INTO intensity VALUES (?,?,?,?,?,?,?,?)",
                    (eid, cid, "relative_sweetness", m["rel_sweet_min"],
                     m.get("rel_sweet_max"), "sucrose = 100",
                     stype, m.get("rel_sweet_note") or sref),
                )
                stats["intensity_rows"] += 1
                intensity_molecules.add(cid)
        # Entity-level intensity rows (e.g. HFCS-55 relative sweetness).
        for row in d.get("entity_intensity") or []:
            cur.execute(
                "INSERT INTO intensity VALUES (?,?,?,?,?,?,?,?)",
                (eid, None, row["metric"], row.get("value_min"),
                 row.get("value_max"), row.get("unit") or "",
                 "composition", row["source_ref"]),
            )
            stats["intensity_rows"] += 1

    # Substitutions + dispositions.
    subs = json.loads((SUPP_DIR / "substitutions.json").read_text())
    versions.add(subs["layer_version"])
    for s in subs["substitutions"]:
        cur.execute(
            "INSERT INTO substitutions VALUES (?,?,?,?,?,?,?)",
            (s["label"], ",".join(s.get("aliases") or []),
             s["resolved_entity_id"], s["resolved_name"], s["kind"],
             s["source_ref"], subs["layer_version"]),
        )
        stats["substitutions"] += 1
    if len(versions) != 1:
        raise SystemExit(f"Inconsistent layer versions across JSON files: {versions}")
    layer_version = versions.pop()
    # Intensity coverage is measured over evidence molecules: molecules of
    # non-derived supplemental entities (pandan, MSG, HFCS, corn syrup).
    # Derived entities (oil blend) reuse native molecules and add no new
    # intensity evidence, so their molecules are not in the denominator —
    # but a molecule is counted as evidence if it belongs to ANY non-derived
    # entity, even if it also occurs in the oil blend.
    evidence_molecules: set[int] = set()
    non_derived = {r[0] for r in cur.execute(
        "SELECT DISTINCT entity_id FROM entity_molecules "
        "WHERE source_type != 'derived'")}
    for eid in non_derived:
        evidence_molecules |= {
            r[0] for r in cur.execute(
                "SELECT pubchem_id FROM entity_molecules WHERE entity_id=?", (eid,))}
    n_intensity = len(intensity_molecules & evidence_molecules)
    n_total = len(evidence_molecules)
    cur.execute("INSERT INTO meta VALUES ('layer_version', ?)", (layer_version,))
    cur.execute("INSERT INTO meta VALUES ('entities', ?)", (str(stats["entities"]),))
    cur.execute("INSERT INTO meta VALUES ('links', ?)", (str(stats["links"]),))
    cur.execute("INSERT INTO meta VALUES ('intensity_coverage_pct', ?)",
                (str(round(100 * n_intensity / n_total, 1) if n_total else 0.0),))
    con.commit()
    con.close()
    stats["layer_version"] = layer_version
    stats["intensity_coverage_pct"] = round(100 * n_intensity / n_total, 1) if n_total else 0.0
    stats["intensity_molecules"] = n_intensity
    stats["total_molecules"] = n_total

    print("Supplemental layer built:", layer_version, "->", SUPP_DB)
    print(f"  entities: {stats['entities']}, links: {stats['links']} "
          f"(100% source-tagged by construction), "
          f"new molecules: {stats['new_molecules']}, "
          f"substitutions: {stats['substitutions']}")
    print(f"  intensity coverage (evidence molecules): {n_intensity}/{n_total} "
          f"({stats['intensity_coverage_pct']}%) with >=1 intensity datapoint "
          f"(derived-entity molecules excluded from denominator)")
    print("Running native-only regression gate (must PASS):")
    if not regression_mod.run():
        raise SystemExit("REGRESSION FAILED — supplemental build rejected")
    return stats


def lookup_substitution(con: sqlite3.Connection, label: str) -> sqlite3.Row | None:
    """Look up a tagged substitution by label/alias in the attached supp DB."""
    try:
        row = con.execute(
            "SELECT * FROM supp.substitutions WHERE lower(label)=lower(?)",
            (label.strip(),)).fetchone()
        if row:
            return row
        for r in con.execute("SELECT * FROM supp.substitutions"):
            aliases = [a.strip().lower() for a in (r["aliases"] or "").split(",")]
            if label.strip().lower() in aliases:
                return r
    except sqlite3.OperationalError:
        return None
    return None
