"""Build a name index for the MCP server's entity resolution.

Reads the local FlavorDB + supplemental sqlite and emits name_index.json:
normalized name / alias / synonym -> FlavorDB entity id + canonical name.
Exact-name matches win over alias matches at lookup time (the server tries
name first, then alias, then synonym — same precedence as the local engine).

Run: python3 build_name_index.py
"""
import json
import re
import sqlite3
from pathlib import Path

SYSTEM = Path.home() / "workspace" / "flavor-research" / "system"
OUT = Path(__file__).resolve().parents[1] / "src" / "flavor_mcp" / "data" / "name_index.json"


def norm(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def main():
    con = sqlite3.connect(SYSTEM / "data" / "flavordb.sqlite")
    rows = list(con.execute("SELECT id, name, alias, synonyms FROM entities"))
    con.execute(f"ATTACH DATABASE '{SYSTEM / 'data' / 'supplemental.sqlite'}' AS supp")
    rows += list(con.execute("SELECT id, name, alias, NULL FROM supp.entities"))

    names, aliases, synonyms = {}, {}, {}
    for eid, name, alias, syn in rows:
        if name:
            names.setdefault(norm(name), eid)
        if alias:
            aliases.setdefault(norm(alias), eid)
        for tok in (syn or "").split(","):
            tok = tok.strip()
            if tok:
                synonyms.setdefault(norm(tok), eid)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "meta": {
            "source": "Local FlavorDB + supplemental sqlite (entity names, "
                      "aliases, synonyms)",
            "entities": len(rows),
            "names": len(names), "aliases": len(aliases),
            "synonyms": len(synonyms),
            "note": "Resolution precedence: exact name, then alias, then "
                    "synonym. Numeric ids resolve directly.",
        },
        "names": names, "aliases": aliases, "synonyms": synonyms,
        "canonical": {str(eid): name for eid, name, _a, _s in rows},
    }, indent=1))
    print(f"entities: {len(rows)}; names {len(names)}, aliases {len(aliases)}, "
          f"synonyms {len(synonyms)}; wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
