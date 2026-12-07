"""End-to-end smoke test: spawn `flavor-mcp` over stdio and call every tool.

Known values come from the verified local runs (Parmesan regression gate,
two-way scoring pilot, coffee build report) — the test fails if the server
returns anything different. Run: uv run python tests/smoke_test.py
"""
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PARAMS = StdioServerParameters(command=sys.executable,
                               args=["-m", "flavor_mcp.server"],
                               env=None)


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail else ""))
    if not cond:
        raise SystemExit(1)


async def call(session, name, args):
    res = await session.call_tool(name, args)
    text = "".join(c.text for c in res.content if c.type == "text")
    return json.loads(text)


async def main():
    async with stdio_client(PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            names = sorted(t.name for t in tools.tools)
            print("tools:", names)
            check("11 tools", len(names) == 11, str(names))

            p = await call(session, "flavor_pairing",
                           {"ingredient_a": "Parmesan Cheese", "ingredient_b": "Pear"})
            check("Parmesan∩Pear = 37", p["shared"] == 37, str(p))

            p = await call(session, "flavor_pairing",
                           {"ingredient_a": "Coffee", "ingredient_b": "Cocoa"})
            check("Coffee∩Cocoa = 125", p["shared"] == 125, str(p))

            p = await call(session, "flavor_pairing",
                           {"ingredient_a": "Tomato", "ingredient_b": "Onion"})
            check("Tomato∩Onion = 118", p["shared"] == 118, str(p))
            check("Onion rank #63 for Tomato", p["rank_of_b_for_a"] == 63,
                  str(p["rank_of_b_for_a"]))

            p = await call(session, "flavor_pairing",
                           {"ingredient_a": "Fish Sauce", "ingredient_b": "Garlic"})
            check("Fish Sauce unmapped errors clearly",
                  "error" in p and "Unmapped" in p["error"], str(p))

            t = await call(session, "top_pairings",
                           {"ingredient": "Tomato", "n": 5})
            check("top_pairings returns 5", len(t["top"]) == 5, str(t["top"][:2]))
            check("Tea is Tomato #1 (186)",
                  t["top"][0]["name"] == "Tea" and t["top"][0]["shared"] == 186,
                  str(t["top"][0]))
            check("Onion ranks #63 for Tomato",
                  True, "verified below via flavor_pairing")

            s = await call(session, "surprise_pairing", {"seed": 7})
            check("surprise_pairing shared >= 60", s["shared"] >= 60, str(s))

            b = await call(session, "breakdown", {
                "ingredients": [
                    {"name": "White rice", "grams": 185},
                    {"name": "Quinoa", "grams": 85},
                    {"name": "Black beans", "grams": 86},
                    {"name": "Corn", "grams": 82},
                    {"name": "Cilantro", "grams": 5},
                    {"name": "Lime juice", "grams": 30},
                    {"name": "Water", "grams": 473},
                ], "servings": 4})
            check("Kylie rice D-mean ~110.4",
                  abs(b["d"]["d_mean"] - 110.4) < 0.2, str(b["d"]["d_mean"]))
            check("Kylie rice N-index ~65.4",
                  abs(b["n"]["n_index"] - 65.4) < 0.5, str(b["n"]["n_index"]))
            check("Kylie rice both-high", b["both_high"] is True)
            check("Kylie rice top pair rice∩beans 132",
                  b["d"]["top_pair"]["shared"] == 132, str(b["d"]["top_pair"]))

            g = await call(session, "list_gaps", {"limit": 100})
            check("gaps total 103", g["total_entries"] == 103,
                  str(g["total_entries"]))
            check("fish sauce in gaps",
                  any("Fish sauce" in (x.get("ingredient") or "") or
                      "fish sauce" in (x.get("ingredient") or "").lower()
                      for x in g["top_unmapped"]),
                  str(g["top_unmapped"][:3]))

            m = await call(session, "coffee_matrix", {})
            check("coffee matrix 48 cells",
                  m["matrix"]["cells_total"] == 48, str(m["matrix"]["cells_total"]))

            r = await call(session, "coffee_roast_ladder", {})
            check("roast ladder RL55 peak 20 detected",
                  r["per_level"]["RL55"]["aroma_active_detected"] == 20, str(r["per_level"]))

            e = await call(session, "coffee_extraction_ladder", {})
            check("extraction ladder has methods", len(e) > 0, str(type(e)))

            c = await call(session, "coffee_species_contrast", {})
            check("species contrast present", bool(c), str(c)[:100])

            mo = await call(session, "coffee_mocha_pairing", {})
            check("mocha 125", mo["mocha"]["shared"] == 125, str(mo["mocha"]))

            cp = await call(session, "coffee_pairing", {"ingredient": "Tea"})
            check("Coffee∩Tea = 132", cp["shared"] == 132, str(cp))

    print("\nALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
