# Gap-closure draft — Fish sauce (2026-12-07)

**Authorized by:** Eugene, main chat 2026-12-06 — close the gaps from FooDB +
published GC-MS papers, pandan pilot first; substitution approval WAIVED for this work,
but every molecule must be tagged by source; 1000x ambition on the graph, bulletproof /
world-class; chase intensity / OAV data too, sparse or not, as comprehensively as possible.
**Prepared:** 2026-12-07 morning PT, research stage (not yet ingested into the system).
**Ingested:** 2026-12-07 — supplemental entity 10006 "Fish sauce" (14 molecules,
2 new molecule rows), supplemental layer rebuilt, regression gate PASS.
Re-run of the Maangchi bulgogi breakdown recorded in
`system/output/breakdowns/maangchi-bulgogi-jeongol-2026-12-06.md`
("Re-run 2026-12-07" section) and JSON
`maangchi-bulgogi-jeongol-2026-12-07.json`.
**Why this one next:** fish sauce was the highest-value gap named in the Maangchi
bulgogi-stew breakdown (2026-12-06, deliciousness 69.5 / nutrition 53.4) — unmapped,
so the stew's score carries a hole. It also sits in the closure queue twice as
unmapped (`system/data/closure-queue.jsonl`: recipe source, and Korean × home cooking ×
fermentation / kimchi-maangchi cell).

## Headline finding — the opposite of pandan: the dominant drivers ARE in FlavorDB

The Thai fish sauce paper's six highest-OAV odorants (OAV > 500) are **all already
FlavorDB molecules**. Unlike pandan, where the dominant odorant (2-AP) was missing and
a count-only entity would have been the wrong ranking, a fish-sauce entity built from
this paper's core set is usable — provided it is OAV-weighted, not count-ranked (see
below). 12 of the paper's 14 consensus odorants map to existing FlavorDB molecules;
2 need new molecule rows first.

## Source paper (primary source — FooDB did not close this one)

Lapsongphon, N.; Yongsawatdigul, J.; Cadwallader, K. R. "Identification and
characterization of the aroma-impact components of Thai fish sauce." *J. Agric. Food
Chem.* 2015, 63(10), 2628–2638. DOI: https://doi.org/10.1021/jf5061248 —
https://pubmed.ncbi.nlm.nih.gov/25730550/ (abstract verified 2026-12-07; full text
paywalled, exact per-compound OAVs NOT recovered — do not invent them).

- Thai premium fish sauce samples; complementary volatile isolation + GC-olfactometry
  (GC-O) + GC-MS. Intermediate/low-volatility odorants by direct solvent
  extraction / solvent-assisted flavor evaporation (DSE-SAFE) + aroma extract dilution
  analysis (AEDA); highly volatile odorants by static headspace dilution analysis
  (SHDA) + headspace SPME.
- AEDA: 9 odorants at log3FD factor ≥ 6. SHDA: 7 headspace odorants at log3FD ≥ 5.
  Concentrations for 21 odorants determined by stable isotope dilution analysis (SIDA)
  and OAVs calculated; **6 had the highest OAVs (> 500)**.
- Aroma recombination + omission studies: acids, aldehydes, and sulfur-containing
  compounds are what make Thai fish sauce smell like fish sauce.
- FooDB check 2026-12-07: web search for a FooDB fish-sauce food page returned no
  recoverable FooDB entry (only compound-level FooDB IDs for individual molecules).
  That is a search result, not proof FooDB's database lacks the food; the paper, not
  FooDB, is the source that closes fish sauce.

## The 14 consensus odorants — OAV tier + FlavorDB mapping (verified 2026-12-07)

OAV tier is as stated in the abstract only: ">500" for the six drivers; exact OAVs
per compound were not recovered. FD tiers: AEDA set log3FD ≥ 6, SHDA set log3FD ≥ 5.
CAS from the FlavorDB rows themselves (checked directly against the local sqlite,
1,788 molecules, 935 entities). No substitution anywhere in this table.

| Compound | Tier | CAS | FlavorDB molecule (PubChem ID) |
|---|:---|---:|---|
| Methanethiol | OAV > 500; SHDA | 74-93-1 | methanethiol 878 |
| 2-Methylpropanal (= isobutyraldehyde) | OAV > 500; SHDA | 78-84-2 | Isobutyraldehyde 6561 |
| 3-Methylbutanal | OAV > 500; AEDA + SHDA | 590-86-3 | 3-Methylbutanal 11552 |
| Dimethyl trisulfide | OAV > 500; SHDA | 3658-80-8 | Dimethyl trisulfide 19310 |
| 3-(Methylthio)propanal (= methional) | OAV > 500; SHDA | 3268-49-3 | 3-(Methylthio)propionaldehyde 18635 |
| Butanoic acid (= butyric acid) | OAV > 500; AEDA + SHDA | 107-92-6 | butyric acid 264 |
| 3-Methylbutanoic acid (= isovaleric acid) | AEDA | 503-74-2 | Isovaleric Acid 10430 |
| 4-Hydroxy-2,5-dimethyl-3(2H)-furanone (= furaneol) | AEDA | 3658-77-3 | 3658-77-3 (row named by CAS) 19309 |
| 4-Hydroxy-2-ethyl-5-methyl-3(2H)-furanone (= homofuraneol) | AEDA | 27538-10-9 | 2-Ethyl-4-hydroxy-5-methyl-3(2H)-furanone 33931 |
| 2-Phenylacetic acid | AEDA | 103-82-2 | Phenylacetic Acid 999 |
| Phenylacetaldehyde | AEDA | 122-78-1 | phenylacetaldehyde 998 |
| 2-Methylbutanal | SHDA | 96-17-3 | 2-Methylbutyraldehyde 7284 |
| (Z)-1,5-Octadien-3-one | AEDA | — (verify at ingest) | **MISSING — no row** |
| o-Aminoacetophenone | AEDA | — (verify at ingest) | **MISSING — no row** |

Notes:
- The 6 OAV > 500 drivers are the fish-sauce signature: 3 sulfur compounds
  (methanethiol, dimethyl trisulfide, methional), 2 branched aldehydes
  (2-methylpropanal, 3-methylbutanal), and butanoic acid. All 6 are in FlavorDB.
- The 2 missing molecules are both AEDA (lower-volatility) odorants, neither in the
  OAV > 500 set. Add them as new molecule rows first (PubChem ID / CAS verified at
  ingest — not asserted here), same pattern as 2-AP for pandan.
- Cross-check (independent paper, same chemistry): Chaiseri et al. GC-MS/SPME-Osme-GCO
  on 4 fish sauces found the same aromas in all samples — fishy (trimethylamine,
  FlavorDB 1146), dirty-socks acids (butanoic/pentanoic/hexanoic/heptanoic), cooked-rice
  / buttery popcorn (2,6-dimethylpyrazine), sweet / cotton candy (benzaldehyde).
  PubMed PMID 18460121. Consistent with the Thai paper; no new core molecules added
  from it — it corroborates, it does not extend.

## Why count-only ranking would mislead here too (different trap than pandan)

Provisional count-only overlaps for the 12 mapped molecules (computed 2026-12-07
against `~/workspace/flavor-research/system/data/flavordb.sqlite`):

- Highest in the whole graph: **Swiss Cheese 12/12**, then Cocoa, Strawberry,
  Raspberry, Guava, Beer at 11/12; Tea, Mushroom, Gooseberry, Sour Cherry, Pineapple,
  Papaya, Grape, Black Currant, Cheddar Cheese at 10/12.
- That ranking is plainly misleading as a "fish sauce pairs with" read: these 12 are
  generic fermentation / Maillard molecules (branched aldehydes and acids, furaneol,
  methional) shared widely across fermented and roasted foods. "Fish sauce ∩ Swiss
  cheese = 12" says the molecules are common, not that the pairing is delicious.
- The distinguishing signal is the **OAV-weighted sulfur combination**, not the count:
  methanethiol + dimethyl trisulfide + methional at OAV > 500 together is what reads
  as fish sauce; the same molecules at low OAV in cheese or cocoa read as background.

**Consequence:** the fish-sauce entity must land as (a) a sourced 14-molecule entity
with the 2 missing rows added first, **plus** (b) the OAV tier carried on every
molecule, with the 6 drivers flagged. Until the OAV layer is in, any fish-sauce
overlap number must carry the flag "count-only — sulfur/OAV weighting not applied,
do not rank on this".

## What this changes in the Maangchi bulgogi stew

- The stew's other ingredients already carry most of these molecules: Garlic 9/12,
  Onion 9/12, Mushroom 10/12, Welsh onion 8/12, Carrot 8/12, Pear 8/12. Fish sauce
  adds almost no *new* molecules to the stew — its contribution is intensity
  (the OAV > 500 sulfur drivers on top of the allium/mushroom block), which is why
  the stew reads savory-deep rather than fishy. Beef itself shares only 2/12.
- Caveat, not a conclusion: the Soy Sauce entity shares 0/12 of these molecules.
  That says the FlavorDB soy-sauce entity is thin or mis-mapped, not that real soy
  sauce lacks them — do not read it as a soy-sauce finding until the soy-sauce
  entity itself is audited.
- Once ingested, re-run the bulgogi breakdown: fish sauce should lift the stew's
  deliciousness score via the OAV-weighted sulfur drivers, and the "vegetables make
  the stew" thesis (93-molecule shared core) gets a cleaner test with the gap closed.

## Ingest checklist (for the main agent / next build step)

1. Add 2 molecule rows: (Z)-1,5-octadien-3-one and o-aminoacetophenone — PubChem ID
   and CAS verified at ingest, never asserted from memory.
2. Add entity "Fish sauce" (Thai premium, per Lapsongphon et al. 2015) with the
   14 molecules, each tagged `source: Lapsongphon-2015` + OAV tier (>500 vs AEDA/SHDA).
3. Re-run the Maangchi bulgogi-stew breakdown and record the delta vs 69.5 / 53.4.
4. Mark the two closure-queue entries closed (recipe source + Korean × home cooking ×
   fermentation cell).
5. Do NOT ship a count-only fish-sauce overlap ranking anywhere (cards, explorer,
   mystery pairing) until the OAV layer is live — same rule as pandan's 2-AP flag.
