"""Data layer for the Flavor MCP server.

All numbers are set intersections or lookups over the shipped JSON bundles:
  - explorer-bundle.json: 940 FlavorDB (+supplemental) ingredients with
    molecule-id lists, precomputed from the local sqlite (see
    system/scripts/build_explorer_bundle.py in flavor-lab).
  - name_index.json: normalized name/alias/synonym -> entity id.
  - nutrition.json: per-100g USDA SR Legacy values for 293 entities
    (see scripts/build_nutrition_bundle.py).
  - coffee_matrix.json: the Coffee Lab bean x roast x extraction matrix.
  - closure-queue.jsonl: current unmapped/thin gap findings.

Nothing here is mocked. An ingredient that cannot be resolved is reported
as unmapped; an ingredient without USDA data is excluded from nutrition
and flagged — never silently filled.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

THIN_MAX = 9      # entities with <=9 molecules are flagged thin
D_THIN_MAX = 5    # ingredients with <=5 molecules are not D-scored

# FDA Daily Values (2,000-kcal diet) used by the N-index — same as the pilot.
DV = {"fiber_g": 28.0, "protein_g": 50.0, "sodium_mg": 2300.0,
      "satfat_g": 20.0, "sugars_g": 50.0}


def _norm(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def _has_bundle(p: Path) -> bool:
    return ((p / "explorer-bundle.json").exists()
            or (p / "explorer-bundle-meta.json").exists())


def find_data_dir() -> Path:
    """Locate the shipped data bundles.

    Precedence: $FLAVOR_MCP_DATA_DIR, then the package's own data dir
    (wheel installs), then a repo checkout's mcp-server/data.
    """
    import os
    env = os.environ.get("FLAVOR_MCP_DATA_DIR")
    if env:
        p = Path(env)
        if _has_bundle(p):
            return p
    pkg = Path(__file__).resolve().parent / "data"
    if _has_bundle(pkg):
        return pkg
    for parent in Path(__file__).resolve().parents:
        cand = parent / "mcp-server" / "data"
        if _has_bundle(cand):
            return cand
        cand2 = parent / "data"
        if _has_bundle(cand2):
            return cand2
    raise FileNotFoundError(
        "explorer-bundle.json (or shards) not found. Set FLAVOR_MCP_DATA_DIR "
        "or run from a flavor-lab checkout (see mcp-server/README.md).")


def _load_bundle(d: Path) -> dict:
    """Load the explorer bundle.

    Single-file form (local builds) or sharded form (repo checkout):
    explorer-bundle-meta.json (meta + molecules + surprise) plus
    explorer-bundle-ingredients-N.json shards. Sharded because the
    full bundle (~457 KB) exceeds single-call transport limits.
    """
    single = d / "explorer-bundle.json"
    if single.exists():
        return json.loads(single.read_text())
    meta = json.loads((d / "explorer-bundle-meta.json").read_text())
    ingredients = []
    for shard in sorted(d.glob("explorer-bundle-ingredients-*.json")):
        ingredients.extend(
            json.loads(shard.read_text())["ingredients"])
    return {"meta": meta["meta"], "molecules": meta["molecules"],
            "surprise": meta["surprise"], "ingredients": ingredients}


class Store:
    def __init__(self, data_dir: Path | None = None):
        self.dir = data_dir or find_data_dir()
        self.bundle = _load_bundle(self.dir)
        self.name_index = json.loads((self.dir / "name_index.json").read_text())
        self.nutrition = json.loads((self.dir / "nutrition.json").read_text())
        self.coffee = json.loads((self.dir / "coffee_matrix.json").read_text())
        self.gap_entries = [json.loads(line) for line in
                            (self.dir / "closure-queue.jsonl").read_text().splitlines()
                            if line.strip()]
        self.variants = json.loads(
            (self.dir / "variants.json").read_text())["variants"]
        self.by_id = {e["id"]: e for e in self.bundle["ingredients"]}
        self.mol_names = self.bundle["molecules"]
        self.meta = self.bundle["meta"]

    # -- resolution ------------------------------------------------------
    def resolve(self, query: str):
        """Return (entity_id, canonical_name, how) or None.

        Precedence: numeric id, exact name, alias, synonym, then a
        hand-verified variant mapping (tagged with its kind) — same as the
        local engine plus the pilots' recorded mappings.
        """
        q = (query or "").strip()
        if not q:
            return None
        if q.isdigit():
            eid = int(q)
            if eid in self.by_id:
                return eid, self.by_id[eid]["n"], "id"
            return None
        n = _norm(q)
        for table, how in (("names", "name"), ("aliases", "alias"),
                           ("synonyms", "synonym")):
            eid = self.name_index[table].get(n)
            if eid is not None and eid in self.by_id:
                return eid, self.by_id[eid]["n"], how
        v = self.variants.get(n)
        if v is not None and v["id"] in self.by_id:
            return v["id"], self.by_id[v["id"]]["n"], v["kind"]
        return None

    def molecules(self, eid: int) -> set[int]:
        return set(self.by_id[eid]["m"])

    def molecule_count(self, eid: int) -> int:
        return len(self.by_id[eid]["m"])

    def is_thin(self, eid: int) -> bool:
        return self.molecule_count(eid) <= THIN_MAX

    # -- pairing ---------------------------------------------------------
    def pairing(self, a_id: int, b_id: int) -> dict:
        """Shared-molecule count + rank of b among a's partners."""
        shared = len(self.molecules(a_id) & self.molecules(b_id))
        # Rank: shared desc, name asc — same ordering as the local engine.
        counts = []
        a_set = self.molecules(a_id)
        for eid, ent in self.by_id.items():
            if eid == a_id:
                continue
            s = len(a_set & set(ent["m"]))
            if s > 0:
                counts.append((s, ent["n"].lower(), eid))
        counts.sort(key=lambda t: (-t[0], t[1]))
        rank = 0
        for i, (s, _name, eid) in enumerate(counts, start=1):
            if eid == b_id:
                rank = i
                break
        return {
            "a": {"id": a_id, "name": self.by_id[a_id]["n"],
                  "molecules": self.molecule_count(a_id),
                  "thin": self.is_thin(a_id)},
            "b": {"id": b_id, "name": self.by_id[b_id]["n"],
                  "molecules": self.molecule_count(b_id),
                  "thin": self.is_thin(b_id)},
            "shared": shared,
            "rank_of_b_for_a": rank,
            "total_partners": len(counts),
            "note": ("Counts only — no intensity/OAV data. Thin entities "
                     "(<=9 molecules) say little; their counts are flagged, "
                     "not hidden."),
        }

    def top_pairings(self, a_id: int, n: int = 10) -> dict:
        a_set = self.molecules(a_id)
        rows = []
        for eid, ent in self.by_id.items():
            if eid == a_id:
                continue
            s = len(a_set & set(ent["m"]))
            if s > 0:
                rows.append({"id": eid, "name": ent["n"],
                             "category": ent.get("c", ""),
                             "shared": s,
                             "thin": len(ent["m"]) <= THIN_MAX})
        rows.sort(key=lambda r: (-r["shared"], r["name"].lower()))
        return {
            "ingredient": {"id": a_id, "name": self.by_id[a_id]["n"],
                           "molecules": self.molecule_count(a_id)},
            "total_partners": len(rows),
            "top": [{**r, "rank": i + 1}
                    for i, r in enumerate(rows[:n])],
        }

    def surprise_pairing(self, seed: int | None = None) -> dict:
        import random
        rng = random.Random(seed) if seed is not None else random.Random()
        pick = rng.choice(self.bundle["surprise"])
        a, b = self.by_id[pick["a"]], self.by_id[pick["b"]]
        return {
            "a": {"id": a["id"], "name": a["n"], "molecules": len(a["m"])},
            "b": {"id": b["id"], "name": b["n"], "molecules": len(b["m"])},
            "shared": pick["s"],
            "note": "Surprising high-sharing pair from the precomputed list "
                    "(shared >= 60, near-identical sets excluded).",
        }

    # -- breakdown + two-way scoring -------------------------------------
    def breakdown(self, ingredients: list[dict], servings: float = 1) -> dict:
        """Pairwise matrix + D/N scores for a recipe.

        ingredients: [{name, grams}]. grams optional (defaults to 100g and
        is flagged as assumed). servings defaults to 1.
        """
        if servings <= 0:
            raise ValueError("servings must be > 0")
        resolved, unmapped, thin, carriers = [], [], [], []
        for ing in ingredients:
            name = (ing.get("name") or "").strip()
            grams = ing.get("grams")
            assumed = grams is None
            grams = float(grams) if grams is not None else 100.0
            if _norm(name) == "water":
                carriers.append({"name": name, "grams": grams,
                                 "note": "carrier — excluded from D and N"})
                continue
            r = self.resolve(name)
            if r is None:
                unmapped.append({"name": name, "grams": grams})
                continue
            eid, canon, how = r
            n_mol = self.molecule_count(eid)
            item = {"name": name, "resolved": canon, "id": eid, "how": how,
                    "grams": grams, "grams_assumed": assumed,
                    "molecules": n_mol}
            if n_mol <= D_THIN_MAX:
                thin.append(item)
            else:
                resolved.append(item)

        pairs = []
        for i in range(len(resolved)):
            for j in range(i + 1, len(resolved)):
                a, b = resolved[i], resolved[j]
                s = len(self.molecules(a["id"]) & self.molecules(b["id"]))
                pairs.append({"a": a["resolved"], "b": b["resolved"],
                              "shared": s, "grams_a": a["grams"],
                              "grams_b": b["grams"]})
        if pairs:
            d_mean = sum(p["shared"] for p in pairs) / len(pairs)
            wsum = sum(p["grams_a"] * p["grams_b"] for p in pairs)
            d_weighted = (sum(p["shared"] * p["grams_a"] * p["grams_b"]
                              for p in pairs) / wsum) if wsum else 0.0
            top = max(pairs, key=lambda p: p["shared"])
            part = sum(1 for item in resolved
                       if any(p["shared"] >= 20 and item["resolved"] in (p["a"], p["b"])
                              for p in pairs))
            participation = 100.0 * part / len(resolved)
        else:
            d_mean = d_weighted = participation = 0.0
            top = None
        band = ("thin" if d_mean < 20 else "moderate" if d_mean < 60
                else "strong" if d_mean < 100 else "exceptional")

        # Nutrition: per-100g USDA values x grams, per serving.
        totals = {k: 0.0 for k in
                  ("kcal", "protein_g", "fat_g", "carb_g", "fiber_g",
                   "sugars_g", "sodium_mg", "satfat_g")}
        no_usda = []
        for item in resolved + thin:
            nut = self.nutrition["entities"].get(str(item["id"]))
            if nut is None:
                no_usda.append({"name": item["resolved"], "id": item["id"]})
                continue
            for k, v in nut["per100g"].items():
                totals[k] += v * item["grams"] / 100.0
        per_serving = {k: round(v / servings, 1) for k, v in totals.items()}
        comps = {
            "fiber": min(100.0, per_serving["fiber_g"] / DV["fiber_g"] * 100),
            "protein": min(100.0, per_serving["protein_g"] / DV["protein_g"] * 100),
            "sodium": max(0.0, 100 - per_serving["sodium_mg"] / DV["sodium_mg"] * 100),
            "satfat": max(0.0, 100 - per_serving["satfat_g"] / DV["satfat_g"] * 100),
            "sugars": max(0.0, 100 - per_serving["sugars_g"] / DV["sugars_g"] * 100),
        }
        n_index = round(sum(comps.values()) / len(comps), 1)
        both_high = band in ("strong", "exceptional") and n_index >= 60

        return {
            "d": {
                "ingredients_scored": len(resolved),
                "d_mean": round(d_mean, 1),
                "d_weighted": round(d_weighted, 1),
                "d_band": band,
                "top_pair": ({k: top[k] for k in ("a", "b", "shared")}
                             if top else None),
                "participation_pct": round(participation, 0),
                "pairs": sorted(pairs, key=lambda p: -p["shared"]),
            },
            "n": {
                "per_serving": per_serving,
                "components": {k: round(v, 1) for k, v in comps.items()},
                "n_index": n_index,
                "note": ("N-index = mean of 5 capped FDA-DV components "
                         "(equal weights = stated convention, not a "
                         "measurement). Does not measure micronutrients, "
                         "processing, glycemic response, or cooking losses."),
            },
            "both_high": both_high,
            "thin_not_scored": [{"name": t["resolved"], "molecules": t["molecules"]}
                                for t in thin],
            "unmapped_gaps": [u["name"] for u in unmapped],
            "carriers": carriers,
            "no_usda_data": [x["name"] for x in no_usda],
            "flags": [f"{t['resolved']}: thin ({t['molecules']} molecules)"
                      for t in thin]
                     + [f"{u['name']}: unmapped gap" for u in unmapped]
                     + [f"{x['name']}: no USDA data, excluded from N"
                        for x in no_usda],
        }

    # -- gaps -------------------------------------------------------------
    def gaps(self, limit: int = 20) -> dict:
        from collections import Counter
        by_cat = Counter(g.get("category", "unknown") for g in self.gap_entries)
        unmapped = [g for g in self.gap_entries if g.get("category") == "unmapped"]
        return {
            "total_entries": len(self.gap_entries),
            "by_category": dict(by_cat),
            "top_unmapped": [
                {"ingredient": g.get("ingredient"), "source": g.get("source"),
                 "date": g.get("date")} for g in unmapped[:limit]],
            "note": ("Closure queue: unmapped/thin ingredients found in "
                     "breakdowns. 'spice' / 'natural flavoring' / colors are "
                     "permanent flagged gaps by design; salt/sugar stay thin "
                     "by nature."),
        }

    # -- coffee ------------------------------------------------------------
    def coffee_pairing(self, ingredient: str) -> dict:
        r = self.resolve("Coffee")
        if r is None:
            raise ValueError("Coffee entity not in bundle")
        coffee_id = r[0]
        other = self.resolve(ingredient)
        if other is None:
            return {"ingredient": ingredient, "resolved": None,
                    "note": "Unmapped — no FlavorDB entity; cannot compute."}
        p = self.pairing(coffee_id, other[0])
        p["ingredient"] = {"id": other[0], "name": other[1], "how": other[2]}
        return p
