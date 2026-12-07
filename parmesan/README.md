# Parmesan — Flavonomics reproduction (research)

Source post: https://www.instagram.com/p/DgcLUEfiC9T/ — Flavonomics, slide 3 (img_index=3)
Caption: Parmesan ice cream + vanilla-poached pear + roasted hazelnuts, via flavour science + restaurant data.

Research-first per Eugene 2026-12-02. FlavorDB CC BY-NC-SA 3.0, FooDB CC BY-NC 4.0 — attribution, non-commercial research only.

## What was pulled
- FlavorDB Parmesan Cheese = entity_id 78, Dairy category. 165 molecules.
  - File: `flavordb_parmesan_78.json` (213,938 bytes, fetched 2026-12-02 PT)
  - List: `flavordb_parmesan_165.txt`
- Flavonomics top-10 transcribed from slide image (see `parmesan_reproduction.svg`):
  butanoic acid, ethyl butanoate, 3-methylbutanal, acetic acid, methional,
  3-methylbutanoic acid, delta-decalactone, dimethyl trisulfide, furaneol, phenylacetaldehyde
  Orange (fruity/creamy): ethyl butanoate, delta-decalactone, furaneol
  Arc degrees in CSV are visual estimates from the post image, not measured OAV.

## Overlap: 6/10 in FlavorDB Parmesan
Present: ethyl butanoate (Ethyl Butyrate, PubChem 7762), 3-methylbutanal (11552),
methional (as 3-(Methylthio)propionaldehyde, 18635), 3-methylbutanoic acid
(Isovaleric Acid, 10430), dimethyl trisulfide (19310), phenylacetaldehyde (998).

Missing in FlavorDB Parmesan 165: butanoic acid, acetic acid, delta-decalactone
(gamma-decalactone 12813 present instead), furaneol.

Literature (Qian & Reineccius, J Dairy Sci) OAV top list includes the missing
acids: 3-methylbutanal, dimethyl trisulfide, methional, phenylacetaldehyde,
ethyl butanoate, acetic, butanoic, hexanoic, octanoic acids as most important.
So Flavonomics ranking is OAV/literature-based, not FlavorDB presence alone.

## Files
- `flavonomics10_vs_flavordb.csv` — 10-row mapping with flavor profiles
- `parmesan_reproduction.svg` — concentric-arc reproduction
- `flavordb_parmesan_78.json` — raw FlavorDB entity (research use, CC BY-NC-SA 3.0)
