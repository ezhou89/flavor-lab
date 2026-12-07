"""Deterministic pairing engine over the local FlavorDB SQLite DB.

All numbers are set intersections computed by SQL/code. Same inputs -> same outputs.
"""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "flavordb.sqlite"
SUPP_DB_PATH = ROOT / "data" / "supplemental.sqlite"

SUPP_ENTITY_COLS = ("id", "name", "alias", "category", "category_readable",
                    "synonyms", "natural_source_name")


def connect() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise SystemExit(f"DB not built yet: {DB_PATH} (run: flavor-system ingest)")
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    if SUPP_DB_PATH.exists():
        con.execute(f"ATTACH DATABASE '{SUPP_DB_PATH}' AS supp")
    return con


def supp_attached(con: sqlite3.Connection) -> bool:
    return con.execute(
        "SELECT COUNT(*) FROM pragma_database_list WHERE name='supp'"
    ).fetchone()[0] == 1


def _supp_links_cte() -> str:
    return """WITH links AS (
        SELECT entity_id, pubchem_id FROM entity_molecules
        UNION ALL
        SELECT entity_id, pubchem_id FROM supp.entity_molecules
    ), ents AS (
        SELECT id, name, category_readable FROM entities
        UNION ALL
        SELECT id, name, category_readable FROM supp.entities
    )"""


def resolve_entity(con: sqlite3.Connection, query: str,
                   layer: str = "all") -> sqlite3.Row | None:
    """Exact resolution: numeric id, else case-insensitive exact name/alias/synonym.

    layer='native' searches FlavorDB only; layer='all' also searches the
    supplemental layer (supplemental entities have ids >= 10001).
    """
    q = query.strip()
    if q.isdigit():
        row = con.execute("SELECT * FROM entities WHERE id=?", (int(q),)).fetchone()
        if row:
            return row
        if layer == "all" and supp_attached(con):
            row = con.execute(
                "SELECT id, name, alias, category, category_readable, "
                "NULL AS synonyms, NULL AS natural_source_name "
                "FROM supp.entities WHERE id=?", (int(q),)).fetchone()
            if row:
                return row
    # Exact NAME match wins over alias (e.g. Lemon 240 vs Lemon Peel Oil 114, both alias 'lemon')
    # Hyphen-insensitive: "high fructose corn syrup" must match "High-Fructose Corn Syrup".
    row = con.execute(
        "SELECT * FROM entities WHERE lower(replace(name,'-',' '))=lower(replace(?,'-',' ')) ORDER BY id", (q,)
    ).fetchone()
    if row:
        return row
    if layer == "all" and supp_attached(con):
        row = con.execute(
            "SELECT id, name, alias, category, category_readable, "
            "NULL AS synonyms, NULL AS natural_source_name "
            "FROM supp.entities WHERE lower(replace(name,'-',' '))=lower(replace(?,'-',' ')) ORDER BY id", (q,)
        ).fetchone()
        if row:
            return row
    row = con.execute(
        "SELECT * FROM entities WHERE lower(replace(alias,'-',' '))=lower(replace(?,'-',' ')) ORDER BY id", (q,)
    ).fetchone()
    if row:
        return row
    if layer == "all" and supp_attached(con):
        row = con.execute(
            "SELECT id, name, alias, category, category_readable, "
            "NULL AS synonyms, NULL AS natural_source_name "
            "FROM supp.entities WHERE lower(replace(alias,'-',' '))=lower(replace(?,'-',' ')) ORDER BY id", (q,)
        ).fetchone()
        if row:
            return row
    # synonym exact token match
    for r in con.execute("SELECT * FROM entities WHERE synonyms LIKE ?", (f"%{q}%",)):
        toks = [t.strip().lower() for t in (r["synonyms"] or "").split(",")]
        if q.lower() in toks:
            return r
    return None


def molecule_set(con: sqlite3.Connection, entity_id: int,
                 layer: str = "all") -> set[int]:
    s = {
        r[0]
        for r in con.execute(
            "SELECT pubchem_id FROM entity_molecules WHERE entity_id=?", (entity_id,)
        )
    }
    if layer == "all" and supp_attached(con):
        s |= {
            r[0]
            for r in con.execute(
                "SELECT pubchem_id FROM supp.entity_molecules WHERE entity_id=?",
                (entity_id,),
            )
        }
    return s


def molecule_rows(con: sqlite3.Connection, cids: set[int]) -> list[sqlite3.Row]:
    if not cids:
        return []
    marks = ",".join("?" * len(cids))
    rows = list(
        con.execute(
            f"SELECT * FROM molecules WHERE pubchem_id IN ({marks}) "
            "ORDER BY lower(common_name), pubchem_id",
            sorted(cids),
        )
    )
    seen = {r["pubchem_id"] for r in rows}
    missing = cids - seen
    if missing and supp_attached(con):
        marks2 = ",".join("?" * len(missing))
        for r in con.execute(
            f"SELECT pubchem_id, common_name, iupac_name, '' AS flavor_profile, "
            f"'' AS fema_flavor_profile, '' AS fooddb_flavor_profile, '' AS odor, "
            f"'' AS taste, '' AS cas_id FROM supp.molecules "
            f"WHERE pubchem_id IN ({marks2})",
            sorted(missing),
        ):
            rows.append(r)
    rows.sort(key=lambda r: ((r["common_name"] or "").lower(), r["pubchem_id"]))
    return rows


def top_pairings(con: sqlite3.Connection, entity_id: int, n: int = 15,
                 layer: str = "all") -> list[dict]:
    """All other entities ranked by shared-molecule count (desc), ties by name asc."""
    if layer == "all" and supp_attached(con):
        rows = con.execute(
            _supp_links_cte()
            + """
            SELECT e.id, e.name, e.category_readable, COUNT(*) AS shared
            FROM links a
            JOIN links b ON a.pubchem_id = b.pubchem_id
            JOIN ents e ON e.id = b.entity_id
            WHERE a.entity_id = ? AND b.entity_id != ?
            GROUP BY e.id
            ORDER BY shared DESC, lower(e.name) ASC
            """,
            (entity_id, entity_id),
        ).fetchall()
        total = con.execute(
            "SELECT (SELECT COUNT(*) FROM entities) + "
            "(SELECT COUNT(*) FROM supp.entities)"
        ).fetchone()[0]
    else:
        rows = con.execute(
            """
            SELECT e.id, e.name, e.category_readable, COUNT(*) AS shared
            FROM entity_molecules a
            JOIN entity_molecules b ON a.pubchem_id = b.pubchem_id
            JOIN entities e ON e.id = b.entity_id
            WHERE a.entity_id = ? AND b.entity_id != ?
            GROUP BY e.id
            ORDER BY shared DESC, lower(e.name) ASC
            """,
            (entity_id, entity_id),
        ).fetchall()
        total = con.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
    out = []
    for rank, r in enumerate(rows, start=1):
        if rank > n:
            break
        out.append(
            {
                "rank": rank,
                "of": total - 1,
                "id": r["id"],
                "name": r["name"],
                "category": r["category_readable"],
                "shared": r["shared"],
            }
        )
    return out


def pair_rank(con: sqlite3.Connection, a_id: int, b_id: int,
              layer: str = "all") -> tuple[int, int, int]:
    """Return (shared_count, rank_of_b_for_a, total_entities-1). Rank by shared desc, name asc."""
    if layer == "all" and supp_attached(con):
        rows = con.execute(
            _supp_links_cte()
            + """
            SELECT e.id, COUNT(*) AS shared
            FROM links a
            JOIN links b ON a.pubchem_id = b.pubchem_id
            JOIN ents e ON e.id = b.entity_id
            WHERE a.entity_id = ? AND b.entity_id != ?
            GROUP BY e.id
            ORDER BY shared DESC, lower(e.name) ASC
            """,
            (a_id, a_id),
        ).fetchall()
        total = con.execute(
            "SELECT (SELECT COUNT(*) FROM entities) + "
            "(SELECT COUNT(*) FROM supp.entities)"
        ).fetchone()[0]
    else:
        rows = con.execute(
            """
            SELECT e.id, COUNT(*) AS shared
            FROM entity_molecules a
            JOIN entity_molecules b ON a.pubchem_id = b.pubchem_id
            JOIN entities e ON e.id = b.entity_id
            WHERE a.entity_id = ? AND b.entity_id != ?
            GROUP BY e.id
            ORDER BY shared DESC, lower(e.name) ASC
            """,
            (a_id, a_id),
        ).fetchall()
        total = con.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
    for rank, r in enumerate(rows, start=1):
        if r["id"] == b_id:
            return r["shared"], rank, total - 1
    return 0, 0, total - 1
