# Flavor Pairing System — Alignment Interview Plan (2026-12-03)

Eugene's call: interview round by round (like the trend radar alignment, 2026-12-02). One round at a time, wait for his answers, recalibrate before continuing. Record every answer here and fold durable decisions into ~/MEMORY.md.

## Already locked (2026-12-02, his calls)
- Research-first. FlavorDB (CC BY-NC-SA 3.0), FooDB (CC BY-NC 4.0), Recipe1M (research-only) fine for research; ask permission later only if commercializing, which he doesn't expect.
- FlavorGraph code Apache 2.0; Ahn Flavor Network dataset CC BY 4.0.
- No invented OAV numbers; arc degrees in the Parmesan reproduction are visual estimates.

## Work done before this interview
- Parmesan Flavonomics chart reproduced from FlavorDB entity 78 (165 molecules; 6/10 Flavonomics top notes present). Files: ~/workspace/flavor-research/parmesan/
- Pear + hazelnut + vanilla overlaps scored 2026-12-03: Parmesan∩Pear 37 (111/787), ∩Hazelnut 19 (273/787, nested in the 37), ∩Vanilla 53 (75/787). Pear∩Hazelnut 103 count-only (full list unreliable). Bartlett pear 20 vs generic 37. Files: ~/workspace/flavor-research/pairing-2026-12-03/
- Source post: Flavonomics, https://www.instagram.com/p/DgcLUEfiC9T/

## Rounds (draft — recalibrate as answers come in)
1. Intent & outcome — what it's for, what success looks like, who it's for
2. What the system does — inputs, outputs, charts/queries, dish concepts vs analysis
3. Data & science — sources, overlap vs OAV weighting, scoring, validation
4. Constraints & resources — licenses (set), compute, budget, scope limits
5. Audience & distribution — just Eugene or others, format (docs/app/notebooks)
6. Execution & roles — build order, prototypes, what Lloyd runs vs what Eugene decides
7. Alignment check — full restatement, Eugene confirms 99.9% match before building

## Round 1 — Intent & outcome (asked 2026-12-03)
Q1. What do you want this system to do for you? Explore pairings, generate dish concepts Flavonomics-style, learn the science, build toward a product — or something else?
Q2. What does success look like — what would make you say "this was worth building"?
Q3. Who is it for — just you, or eventually other people too?
Q4. How deep: reproduce Flavonomics-style charts for any ingredient on demand, or go beyond them (pairing rankings, novel combos, full dish generation)?
Q5. Anything it should explicitly NOT do?

## Input from main chat (2026-12-04) — fold into later rounds, don't derail Round 1
Hooks/formats deep dive: ~/workspace/goals/30m-liquid-in-3-years/files/flavor-food-hooks-deep-dive-2026-12-04.md
- Flavor-science content: small but save/buyer-intent heavy (Flavonomics carousels, flavor wheels, pairing guides). Food entertainment: massive, system-irrelevant (hack reactions, "tastes like X" claim tests, texture ASMR).
- Bridge format: serialized pairing experiments ("Day N Food Pairing Experiments" — book pairing → cook → rate /10 → tease next); a pairing system naturally feeds it.
- Open scoping questions for later rounds: (a) is content output in scope for the system at all? (b) if yes, chart carousels (authority) vs experiment series (growth)? (c) who cooks/tests?

## Answers

### Voice call, 2026-12-04 ~15:51–16:04 PT (one question at a time, his pick of format)
Recorded 2026-12-04 from the Flavor Pairing System side-chat transcript (user messages 2026-12-04T23:51:40Z–2026-12-05T00:04:04Z). Wording below is his; bracketed notes are Lloyd's routing, not his calls. Interview was still live at recording time — last question asked, answer pending (see end).

- **Purpose (Q1) — all of it, forwards and backwards:** explore pairings, generate dish concepts Flavonomics-style, learn the science, build toward a product — PLUS the reverse direction: dissect published dishes/recipes (e.g. a Michelin-star chef's Instagram dish) and highlight the flavor elements, and show how to combine items to make them taste like a different item. His words: "plenty of opportunities … to build forwards and backwards from a data product."
- **Success (Q2):** a working prototype for himself (he tests things in the kitchen) AND something shareable publicly — that public/shareable side is the content play.
- **Audience (Q3) — dogfood first, Rick Rubin rule:** primarily himself; "If I don't like it, no one else will." No need to scale to a billion people; it should resonate with others interested in the same things.
- **Depth (Q4) — go deep:** he has a PhD in drug development; this is right up his alley. Deep chemistry is good — "go as deep as possible to start and then we can think of ways to cut and curate a little better in the future … to make sure that we're not losing the plot." [Science layer: full depth first, curation/edit for clarity second.]
- **Data-viz bar (his addition):** storytelling with data — a single snapshot must make the viewer understand why it matters / the "so what." No fantastical visualizations without a so-what at the end; get that core piece in first.
- **Output format — polished visual he would post:** "A polished visual that I would post for sure" (not just a kitchen note; the polished visual still serves as his kitchen reference).
- **Data sources:** yes to the NC-licensed datasets, AND pull in published recipes (APIs exist; use graph theory to connect the dots). [Consistent with the locked research-first / NC-license call above; commercial permission question stays parked unless commercializing.]
- **Content lens — "Why is this delicious?":** apply it to famous dishes by Michelin-star / celebrity chefs AND to junk food / fast food; use the flavor graph to generate content around that question.
- **Dual lens on every visual (his correction to "why is this delicious" alone):** taste is subjective, so layer 1 = objective why-it's-delicious (science/pairing), layer 2 = subjective fit — "if you like X you might love this / you might hate this if you hate XYZ food." Confirmed: build the dual lens into every visual going forward.
- **Recipe-generation angle (his addition):** target-flavor bridging — e.g. make a healthy thing he hates eating taste more like pizza. System suggests swaps/pairings toward a craved target profile. "That sounds like a lot of fun."

### Still open at recording time
- Q5 (explicit NOT-do) not yet asked/answered.
- Last question asked 2026-12-05T00:04:04Z (assistant labelled it "Round four"): kitchen use format — screen/tablet in the kitchen, printable sheet next to the stove, or both? Awaiting his answer.
- Round numbering from here should be recalibrated against the 7 draft rounds above (several Round 2–5 topics were touched early in the voice call: outputs, data sources, audience, format).

### Later in the same call (2026-12-04, after the recording above)
- **Kitchen format — screen-first:** main job is generating content/visuals as he dogfoods; screen version is the working kitchen tool and post source. Print deferred unless a real need shows up. (His pushback on the question's purpose noted: content/visuals are primary, kitchen use secondary.)
- **No preference tracking (NOT-do, answered in effect):** "just keep it as a one-off creation each time. I don't think we currently need to do preferences. We're just kind of going high volume on this just for content creation and interest."
- **Scope doc requested by Eugene** ("Do you have a document for the scope and plan? for me to review and for you to use as your own reference?") — written: flavor-system-scope-and-plan-2026-12-04.md (same folder).
- **Infrastructure approved** (his "Yeah, that sounds good"): build locally on Lloyd's machine in the flavor-research workspace (Python/uv data side, local files/SQLite-DuckDB, no server); deploy phase 1 = visuals delivered in chat, no hosting (keeps NC data local/research-only); phase 2 = Muse Space phone page if earned; phase 3 = Railway API/Postgres only if it outgrows that. Testing: Lloyd regression-checks against the Parmesan baseline; Eugene kitchen-tests and gives the verdict.
- **Grounding/determinism locked + build approved:** "Make sure the graphs are grounded so that the science and the data matches reality. And then let's just start building. Go for it." Rules: math from code/database lookups and set intersections, never LLM guessing; every molecule traces to a FlavorDB entity + PubChem ID; ingredients map to database entities or are flagged unmapped/gap, never silently guessed; generation = graph traversal with explicit inspectable scoring; estimates labelled as estimates. Lloyd narrates/curates computed results; Eugene's kitchen verdict is ground truth.
- **First test set (his picks, classics first — "They need to make sense. And then we can get weird"):** Parmesan+vanilla rejected ("a weird combination … Flavonomics was just using to rage bait clicks"). Phase 1 graph-validity standalones: apple, cinnamon, tomato, basil, lemon (chemical profiles). Phase 2 pairings built from the standalones: apple + cinnamon, tomato + basil. Three breakdowns: Doritos (simpler than a burger — fewer ingredients), Heinz ketchup, soy sauce (his pick over Nutella/Oreo; guacamole declined). Margherita pizza dropped from the breakdown list in favor of ketchup.

### Phase 2 breakdowns run (2026-12-05)
- Eugene approved the pulled ingredient lists ("Sure let's try"). Defaults applied where unspecified: thin entities include-but-flag; NO substitutions (unmapped stay gaps); Kikkoman retail 4-ingredient label.
- Results (phase2-breakdown-results-2026-12-05.md): Soybean∩Wheat 104 (#114); Heinz Tomato∩Onion 118 strongest (Tomato∩Vinegar 35); Doritos Corn∩Tomato 130 top pair, Corn∩Cheddar 49. Cheddar/Romano/Whey/Buttermilk exact-match (prep-file correction). Bell peppers + MSG gaps; Capsicum/Skimmed Milk substitutions pending his confirm.
