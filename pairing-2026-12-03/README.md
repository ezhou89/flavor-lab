# Parmesan + pear + hazelnut — FlavorDB pairing check (2026-12-03)

Research-first per Eugene 2026-12-02. FlavorDB CC BY-NC-SA 3.0 — attribution, non-commercial research only.
Source dessert: Flavonomics Instagram post DgcLUEfiC9T slide 3 — Parmesan ice cream + vanilla-poached pear + roasted hazelnuts.
Prior step: `../parmesan/` (Parmesan entity 78, 165 molecules; 6/10 Flavonomics top notes present in FlavorDB).

Method: FlavorDB Entity Search + Detailed Flavor Pairing Analysis, read live 2026-12-03 07:07–07:23 PT (read-only, no sign-in). Counts cross-checked locally against `../parmesan/flavordb_parmesan_78.json`.

## Entities
- Parmesan Cheese — id 78, Dairy, Cattle (Bos taurus), 165 molecules. https://cosylab.iiitd.edu.in/flavordb/entity_details?id=78
- Pear — id 202, Fruit, Pyrus communis, 149 molecules (generic common pear; Bartlett Pear is a separate variety entity sharing only 20 with Parmesan — choice matters). https://cosylab.iiitd.edu.in/flavordb/entity_details?id=202
- Hazelnut — id 293, Nut, Corylus, 109 molecules (only Hazelnut entity; raw vs roasted not distinguished; do not confuse with separate "Filbert" entity, 36 shared with Parmesan). https://cosylab.iiitd.edu.in/flavordb/entity_details?id=293
- Vanilla — id 245, Fruit Essence, Vanilla, 174 molecules. https://cosylab.iiitd.edu.in/flavordb/entity_details?id=245

## Overlaps (FlavorDB shared-molecule counts)
- Parmesan ∩ Pear = **37** (rank 111th of 787 for Parmesan, tied). Full list in `parmesan-pear-37.csv`. Locally verified: all 37 PubChem IDs present in Parmesan 165.
- Parmesan ∩ Hazelnut = **19** (rank 273rd of 787, tied). Full list in `parmesan-hazelnut-19.csv`. Locally verified: all 19 present in Parmesan 165, and all 19 are also in the Parmesan–Pear 37 — so three-way Parmesan∩Pear∩Hazelnut = 19.
- Pear ∩ Hazelnut = **103** reported (103/109 of Hazelnut, 103/149 of Pear; rank 14 tie on Hazelnut page). **Full 103 list NOT reliably retrieved** — two detail-table captures disagreed (display bug; one included Ethyl 2-Methylbutyrate 12206, on Pear but not Hazelnut). Count was stable across loads/directions; list is not claimed. Confirmed on both entity pages: epicatechin family (72276, 107905, 72277, 65064), 2,3-butanedione 650, salicylic acid 338, tributyrin 6050, vanillin 1183.
- Parmesan ∩ Vanilla = **53** (rank 75th of 787, tied) — stronger direct overlap than Pear (37) or Hazelnut (19). List not retrieved.

Pairing pages: https://cosylab.iiitd.edu.in/flavordb/food_pairing?id=78 · ?id=202 · ?id=293

## Read against Flavonomics' top 10
Only 3 of the 10 strongest Parmesan notes sit in the shared overlaps: 3-methylbutanal (11552), methional as 3-(methylthio)propionaldehyde (18635), phenylacetaldehyde (998) — all three in both Pear and Hazelnut overlaps. Ethyl butanoate (7762, fruity/orange arc) is in Parmesan but in neither overlap. The 4 notes missing from FlavorDB Parmesan (butanoic acid, acetic acid, delta-decalactone, furaneol) are in neither overlap either. So FlavorDB shared-count alone does not explain Flavonomics' arc ranking (OAV/literature-based, per `../parmesan/README.md`) — the dessert's logic is not "most shared molecules wins."

## Caveats (preserve, do not smooth over)
- Pairing detail view has a heading/image display bug (wrong entity shown, count correct); lists identified by clicked row + count and spot-verified on entity pages.
- Pear pairing top-10 values varied between loads; the three target counts (37/19/103) were stable.
- Hazelnut entity does not distinguish raw vs roasted — roasted-hazelnut Maillard/pyrazine notes (e.g. filbertone chemistry) are not separately modelled here.
- No dummy data: arc degrees remain visual estimates; no OAV numbers invented.

## Files
- `parmesan-pear-37.csv` — 37 shared molecules (name, PubChem ID)
- `parmesan-hazelnut-19.csv` — 19 shared molecules (name, PubChem ID)
- This README.
