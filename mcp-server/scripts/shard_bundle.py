"""Shard the explorer bundle for transport.

The full bundle (~457 KB) exceeds the GitHub MCP push_files per-argument
limit (~128 KB), so the repo ships it sharded:

  explorer-bundle-meta.json          meta + molecules + surprise (~56 KB)
  explorer-bundle-ingredients-0..5.json   940 ingredients in 6 shards (~79 KB each)

data.py loads the single file when present, else reassembles the shards.
Re-run after rebuilding the bundle:

  python3 scripts/shard_bundle.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "src" / "flavor_mcp" / "data"
N_SHARDS = 6


def main():
    bundle = json.loads((DATA / "explorer-bundle.json").read_text())
    meta = {"meta": bundle["meta"], "molecules": bundle["molecules"],
            "surprise": bundle["surprise"]}
    (DATA / "explorer-bundle-meta.json").write_text(json.dumps(meta))
    ingredients = bundle["ingredients"]
    per = (len(ingredients) + N_SHARDS - 1) // N_SHARDS
    for i in range(N_SHARDS):
        chunk = ingredients[i * per:(i + 1) * per]
        (DATA / f"explorer-bundle-ingredients-{i}.json").write_text(
            json.dumps({"ingredients": chunk}))
    sizes = {p.name: p.stat().st_size for p in sorted(DATA.glob("explorer-bundle-*.json"))}
    for name, size in sizes.items():
        print(f"{name}: {size // 1024} KB")
    assert max(sizes.values()) < 110_000, "a shard exceeds the transport limit"
    print(f"sharded {len(ingredients)} ingredients into {N_SHARDS} parts")


if __name__ == "__main__":
    main()
