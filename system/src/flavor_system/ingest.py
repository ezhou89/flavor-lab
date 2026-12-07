"""FlavorDB ingestion: fetch entities_json per ID, cache raw JSON, build SQLite DB.

Read-only, no sign-in. Polite rate limits: <=8 concurrent, small delay.
Re-runs skip IDs already cached in data/raw/.
"""
import json
import sqlite3
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://cosylab.iiitd.edu.in/flavordb/entities_json?id={}"
ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "flavordb.sqlite"
ID_MIN, ID_MAX = 1, 1000


HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
    "Accept": "application/json",
}


def _fetch_one(eid: int) -> tuple[int, str]:
    path = RAW_DIR / f"{eid}.json"
    if path.exists() and path.stat().st_size > 0:
        return eid, "cached"
    url = BASE.format(eid)
    for attempt in range(3):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                body = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and attempt < 2:
                time.sleep(15 * (attempt + 1))  # backoff: server rate-limits hard
                continue
            return eid, f"http-{e.code}"
        except Exception as e:  # noqa: BLE001
            if attempt < 2:
                time.sleep(5)
                continue
            return eid, f"error:{type(e).__name__}"
    if not body.strip():
        return eid, "empty"
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return eid, "bad-json"
    if not isinstance(data, dict) or "entity_id" not in data:
        return eid, "no-entity"
    path.write_bytes(body)
    time.sleep(0.4)  # polite pacing; 8-thread bursts trigger 403s
    return eid, "fetched"


def fetch_all() -> dict:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    ids = list(range(ID_MIN, ID_MAX + 1))
    with ThreadPoolExecutor(max_workers=2) as ex:
        for eid, status in ex.map(_fetch_one, ids):
            counts[status] = counts.get(status, 0) + 1
            if status not in ("cached", "fetched", "http-404", "empty", "no-entity"):
                print(f"  id {eid}: {status}", flush=True)
    return counts


def build_db() -> dict:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.executescript(
        """
        CREATE TABLE entities (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            alias TEXT,
            category TEXT,
            category_readable TEXT,
            synonyms TEXT,
            natural_source_name TEXT
        );
        CREATE TABLE molecules (
            pubchem_id INTEGER PRIMARY KEY,
            common_name TEXT,
            iupac_name TEXT,
            flavor_profile TEXT,
            fema_flavor_profile TEXT,
            fooddb_flavor_profile TEXT,
            odor TEXT,
            taste TEXT,
            cas_id TEXT
        );
        CREATE TABLE entity_molecules (
            entity_id INTEGER NOT NULL REFERENCES entities(id),
            pubchem_id INTEGER NOT NULL REFERENCES molecules(pubchem_id),
            PRIMARY KEY (entity_id, pubchem_id)
        );
        CREATE INDEX idx_em_entity ON entity_molecules(entity_id);
        CREATE INDEX idx_em_mol ON entity_molecules(pubchem_id);
        """
    )
    n_ent = n_mol = n_link = 0
    seen_mol: set[int] = set()
    for path in sorted(RAW_DIR.glob("*.json"), key=lambda p: int(p.stem)):
        try:
            d = json.loads(path.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        eid = d.get("entity_id")
        if eid is None:
            continue
        cur.execute(
            "INSERT OR REPLACE INTO entities VALUES (?,?,?,?,?,?,?)",
            (
                eid,
                d.get("entity_alias_readable") or "",
                d.get("entity_alias") or "",
                d.get("category") or "",
                d.get("category_readable") or "",
                d.get("entity_alias_synonyms") or "",
                d.get("natural_source_name") or "",
            ),
        )
        n_ent += 1
        for m in d.get("molecules") or []:
            cid = m.get("pubchem_id")
            if cid is None:
                continue
            if cid not in seen_mol:
                seen_mol.add(cid)
                cur.execute(
                    "INSERT OR REPLACE INTO molecules VALUES (?,?,?,?,?,?,?,?,?)",
                    (
                        cid,
                        m.get("common_name") or "",
                        m.get("iupac_name") or "",
                        m.get("flavor_profile") or "",
                        m.get("fema_flavor_profile") or "",
                        m.get("fooddb_flavor_profile") or "",
                        m.get("odor") or "",
                        m.get("taste") or "",
                        m.get("cas_id") or "",
                    ),
                )
                n_mol += 1
            cur.execute(
                "INSERT OR IGNORE INTO entity_molecules VALUES (?,?)", (eid, cid)
            )
            n_link += cur.rowcount
    con.commit()
    con.close()
    return {"entities": n_ent, "molecules": n_mol, "links": n_link}
