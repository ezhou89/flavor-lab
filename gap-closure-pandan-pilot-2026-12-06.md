# Gap-closure pilot — Pandan (2026-12-06)

**Authorized by:** Eugene, main chat 2026-12-06 ~17:41–17:47 PT — close the gaps from FooDB +
published GC-MS papers, pandan pilot first; substitution approval WAIVED for this work,
but every molecule must be tagged by source; 1000x ambition on the graph, bulletproof /
world-class; chase intensity / OAV data too, sparse or not, as comprehensively as possible;
set a completion goal for the whole effort.
**Prepared:** 2026-12-06 evening PT, research stage (not yet ingested into the system).

## Headline finding — do NOT ship pandan as a count-only entity

The single most important pandan odorant, 2-acetyl-1-pyrroline (2-AP), **is not in
FlavorDB at all** — no molecule row matches it by name or IUPAC, and none of its near
neighbours (1-pyrroline, 2-propionyl-1-pyrroline, 2-acetylpyrrole) may stand in for it
under the no-substitution rule. The other 12 of the paper's 13 core volatiles *are*
already FlavorDB molecules, but they are generic aldehydes / esters / ketones shared
widely. A 12-molecule count-only pandan entity would therefore badly understate pandan:

- Provisional count-only overlaps (12 mapped molecules only, 2-AP excluded — computed
  2026-12-06 against `~/workspace/flavor-research/system/data/flavordb.sqlite`):
  pandan ∩ Chicken 1 (butyraldehyde only); ∩ Rice 3 (phenylacetaldehyde, hexanal,
  nonanal); ∩ Ginger 4; ∩ Garlic 2; ∩ Welsh onion 2.
- The highest-overlap entity in the whole graph for that 12-set is **Apple (9/12)** —
  plainly misleading as a "pandan pairs with" read.
- By OAV the picture inverts: 2-AP OAV 718–1080, ethyl caprate up to 712, ethyl
  laurate up to 206, nonanal up to 203. Count-only ranking without 2-AP is not a
  weaker version of the truth; it is the wrong ranking.

**Consequence:** the pilot must land as (a) a sourced pandan entity **plus** (b) the
OAV layer, with 2-AP added as a new molecule row first (PubChem ID / CAS to be
verified at ingest — not asserted here). Until 2-AP is in, any pandan overlap number
must carry the flag "excludes 2-AP, the dominant odorant — do not rank on this".

## Source paper (primary source — FooDB did not close this one)

Li, S.; Luo, Y.; Chen, X.; Wu, Z. et al. "Comprehensive Characterization of Aroma
Profile of 'Glutinous Rice' Flavor in *Pandanus amaryllifolius* Roxb. Using
HS–SPME–GC–O–MS and HS-GC-IMS Technology Coupled with OAV." *Foods* 2025, 14, 935.
DOI: https://doi.org/10.3390/foods14060935 — https://www.mdpi.com/2304-8158/14/6/935
(open access; PMC table: https://pmc.ncbi.nlm.nih.gov/articles/PMC11941618/table/foods-14-00935-t002/)

- Fresh pandan leaves (Hainan, China, Sept 2022), plus sun-dried and freeze-dried;
  HS-SPME-GC-O-MS + HS-GC-IMS; 93 volatile compounds identified, 72 by SPME-GC-O-MS
  (Table 2, with CAS, formula, relative concentration mg/kg per treatment T1-1 fresh /
  T1-2 sun-dried / T1-3 freeze-dried), 43 with OAV > 1 (Table 3).
- **13 compounds common to all three treatments** are the paper's core pandan aroma:
  fresh 31 / sun-dried 28 / freeze-dried 18 key odorants, of which these 13 are shared.
- FooDB check 2026-12-06: site search for pandan / *Pandanus amaryllifolius* on
  foodb.ca returned no pandan food page — no recoverable FooDB entry found. That is
  a search result, not proof FooDB's database lacks the plant; the paper, not FooDB,
  is the source that closes pandan.

## The 13 core volatiles — OAV ranges + FlavorDB mapping (verified 2026-12-06)

OAV ranges are across the three treatments, as stated in the paper §3.4. CAS from
Table 2. FlavorDB PubChem IDs checked directly against the local sqlite
(1,788 molecules, 935 entities).

| Compound | OAV range | CAS | FlavorDB molecule (PubChem ID) |
|---|---:|---|---|
| 2-acetyl-1-pyrroline (2-AP) | 718–1080 (highest; FD 256–512) | — (not in Table 2 list) | **MISSING — no row** |
| Hexanal | 34–74 | 66-25-1 | Hexanal 6184 |
| Nonanal | 115–203 | 124-19-6 | Nonanal 31289 |
| Phenylacetaldehyde | 66–85 | 122-78-1 | phenylacetaldehyde 998 |
| β-Cyclocitral | 4.3–12.6 | 432-25-7 | beta-Cyclocitral 9895 |
| Butanal | 2.8–7.8 | 123-72-8 (butyraldehyde) | butyraldehyde 261 |
| Ethyl caprylate (= ethyl octanoate) | 3.1–37.8 | 106-32-1 | Ethyl Octanoate 7799 |
| Ethyl nonanoate | 6.8–21.9 | 123-29-5 | Ethyl Nonanoate 31251 |
| Ethyl caprate (= ethyl decanoate) | 87–712 | 110-38-3 | Ethyl Decanoate 8048 |
| Ethyl laurate (= ethyl dodecanoate) | 107–206 | 106-33-2 | Ethyl dodecanoate 7800 |
| 3-Hydroxy-2-butanone (= acetoin) | 0.44–2.43 | 513-86-0 | acetoin 179 |
| Acetophenone | 5.2–27.4 | 98-86-2 | Acetophenone 7410 |
| α-Ionone | 22.6–124.5 | 127-41-3 | Alpha-Ionone 5282108 |

Notes:
- 3-hydroxy-2-butanone's OAV range dips below 1 in one treatment — keep it in the
  13-core (the paper's consensus set) but flag its OAV as treatment-dependent.
- 2-AP is the only nitrogenous compound in the 13; aroma types roasted + sweet.
- The paper's Table 3 also lists 18 fresh-only characteristic odorants (e.g.
  nonanoic acid, butyl acrylate, decyl aldehyde, (2E,6E)-nona-2,6-dienal, OAV > 50)
  and sun-dried-only ones (3-buten-2-one, ethyl undecanoate, OAV ~1000). Those are
  treatment-specific, NOT core — do not add them to the pandan entity; they belong
  in a treatment-note, if anywhere.

## Heated vs fresh — why 2-AP applies to the Hainan chicken case

- Kasetsart J. (Nat. Sci.) 40 (Suppl.) 67–74 (2006), Cheetangdee & Chaiseri:
  fresh pandan leaves contain **no** ACPY; heating at 100 °C for 10 min at pH 7
  generates it (control 19.86 ng/g; proline / ornithine / glutamic-acid addition
  raises it to ~24–27 ng/g). ACPY was the only compound with pandan aroma character
  by GC-olfactometry; most other compounds had OAV < 1 in that heated preparation.
  Pandan in Hainan chicken stock is heated, so the 2-AP core applies there.
- Jiang (1999), solvent extraction of fresh leaves: 22 compounds, 3-methyl-2(5H)-
  furanone dominant at >70% of total volatiles. That compound IS a FlavorDB molecule
  (30945) but it is **not** in Li et al.'s 13-core and its dominance is
  method-dependent (solvent extraction vs headspace). Keep it OUT of the pandan core;
  note it as a method-dependent flag, not a core molecule.

## Gap-closure plan + completion goal (Eugene: "set a goal for yourself")

**Completion goal for the whole effort:** every gap ingredient encountered in
Phase 2, the chef-breakdown pipeline, and future breakdowns reaches one of two
terminal states — (1) a **sourced entity** (molecules traced to FlavorDB, FooDB, or
a named paper, each tagged by source, with OAV collected wherever a paper reports
it), or (2) a **permanent flagged gap** with the reason recorded (e.g. "natural
flavoring" / "spice" — unresolvable by design; salt / sugar — thin by nature).
No gap stays "undecided". Coverage metric: % of gap ingredients in a terminal state;
OAV coverage: % of sourced entities with at least one OAV-bearing molecule.
Regression gate (Parmesan 165 / ∩Pear 37 / ∩Hazelnut 19 / ∩Vanilla 53) must still
pass after every ingest.

**Queue after pandan (in order):**
1. Phase-2 leftovers: MSG, HFCS / corn-syrup notes, maltodextrin, oils (thin/flag
   decisions), "spice" + "natural flavoring" (permanent flags), Skimmed Milk /
   Capsicum substitutions (still awaiting his confirm/deny — defaults stand as no).
2. Chef-pipeline gaps surfaced by the Thai pick (@hotthaikitchen): galangal, kaffir
   lime leaf, shrimp paste — none in FlavorDB today; expect paper-sourced entities.
3. Whatever each chef breakdown surfaces next — breakdowns log unmapped / thin
   ingredients as gap findings feeding back into this queue (his Dec 6 definition
   of dogfood: test the graph's validity, not recipes he'd cook).

**Next step (for the main agent, no new decision needed from Eugene — he already
authorized this track):**
1. Verify 2-AP's PubChem ID + CAS via PubChem, add it as a new molecule row tagged
   `source: Li2025 Foods 14:935`, then create the sourced Pandan entity with the
   13 molecules above, each tagged by source.
2. Add the OAV column / OAV-weighted view to the system before publishing any
   pandan ranking — count-only pandan overlaps must not be presented as rankings.
3. Re-run the Hainan chicken breakdown with pandan included and update
   `hainan-chicken-2026-12-06.md` with the OAV-weighted read.
4. Chef breakdowns: run only once Eugene picks accounts from the shortlist
   (`chef-account-shortlist-2026-12-06.md` — recommended first three: Half Baked
   Harvest Chicken Tamale Casserole, Ambitious Kitchen Arroz con Pollo Verde,
   Maangchi bulgogi stew). Do not jump ahead of that pick.
