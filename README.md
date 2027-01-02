# Anime fingerprints

Run `python fingerprint.py` with Python 3.10 or newer. It prints every change in winner since Review 3 and writes CSV, JSON and Markdown files to `fingerprint-results/`. The [current results](current/matches.csv), [Landmine breakdown](current/landmines.csv) and [peak experiments](current/peak_exclusivity.csv) use the embedded ratings. No extra packages are required.

## What the declining shapes are meant to capture

| Archetype | What I want the graph to show | Why the scoring works this way |
|---|---|---|
| Long Goodbye | The ratings quietly trickle down over the course of the installment. | A persistent downward trend and a middle that participates in the decline help distinguish gradual erosion from one bad stretch at the end. |
| Late Fade | The show holds up until near the end, then slips by a modest amount. The ending can still bounce around. | Reward a similar opening and middle and favor a decline near one point. Individual ending episodes can recover. A big cliff earns less. |
| The Collapse | A sudden, large drop leaves the ending at a much lower level. The ending itself can be volatile. | Give the sustained drop more weight than the first step. Check that the step is unusual for this show. If the ending resembles the opening, the graph may instead reflect a strong middle, as in Shooting Star. |

These are design goals. Long Goodbye currently measures trend rather than imposing a separate quietness threshold. The Collapse can begin any time after the first third if it leaves a lower remainder. Late Fade specifically requires a break after at least two thirds of the episodes.

## Classifier vocabulary

| Primary families | Active names |
|---|---|
| Trends | Gentle Rise, Gentle Fade, Slow Burn, Long Goodbye |
| Changes in level | Second Wind, Late Bloomer, False Dawn, The Collapse, Late Fade, Staircase, Reverse Staircase |
| High points | Final Boss, Shooting Star, Singular Peak, Double Peak, Triple Peak and higher counts |
| Recovery and valleys | The Phoenix, Midseason Abyss |
| Variation and stability | Heart Monitor, Sawtooth, Fortress, Flatline, Death Throes |

Higher counts display as Quadruple, Quintuple or Sextuple Peak, then a number followed by Peak. Twin Peaks and Mountain Range are older internal names. The Landmine is a secondary trait. Death Throes is a primary archetype.

| Secondary traits | Active names |
|---|---|
| Scenes and arcs | Scene Merchant, Clutch Finisher, Bottle Specialist, Anthology |
| Ratings and peaks | Glass Cannon, Comfort Watch, All Killer, Carried by Peaks, Big Swings, Absolute Peak, Your Eggcellence, 10 or bust |
| Local patterns | Pilot Merchant, Post-climax Hangover, Chaotic Opening, Chaotic Finish, The Landmine |
| Other comparisons | Stronger Together, Sequel Syndrome |

Fallback labels are Empty state for no scores, Too Early to Call for one to five, then Simply good (mean ≥8), Simply average (5 to below 8) and Simply bad (below 5) when no pattern qualifies.

## Current results

[Scoring guide](SCORING.md) · [Late Fade tests](current/fade_trials.csv) · [All decline splits](current/declines.csv) · [Peak map for ten random series and Naruto](current/peak_map.md)

**BlueLock S1** is the only installment whose winning archetype changes since the [previous tuning pass](https://github.com/gitgudoizys/finerprinty/commit/abd3c0f4739f9fc86675649c88e60315b6f8f52d). Late Fade falls from 69.99 to 63.57 and Heart Monitor wins at 69.89. Nabari no Ou retains Late Fade at 71.04. Both consistency tests preserve all winners. Landmine now requires recovery on each side of every dip or group of dips. It loses two matches.

**Beta Version** remains the default peak rule. The current run finds 107 primary matches and 80 secondary assignments across 39 eligible installments. Eleven shorter entries retain their fallback. A peak qualifies in 31 installments and wins in nine.

**E4** is a trial that uses D3 relief and gives Coverage points to complete borders of multi-episode peaks. It chooses Naruto S1 E12–19 + E27–29 at 75.40 ahead of the shorter pair at 72.35 and Heart Monitor at 74.51. It changes six sets of peak regions from Beta while keeping the same overall winners.

[All 22 peak settings](current/peak_exclusivity.csv) · [All 216 candidate combinations](current/peak_candidates.csv) · [Per-peak SD and rivals](current/peak_variance.csv)

Run `python -m unittest` to test the rules. In Python, compare any of the settings in `EXPERIMENTS` using the following example.

```python
import fingerprint as f

f.initialize(f.SNAPSHOT)
beta = f.runset()
options = {}
alternative = f.runset(experiment="E4", candidates=options)
fade_tests = {mode: f.runset(fade_mode=mode) for mode in f.FADE_MODES}
i = next(i for i in f.order if f.short(i) == "Naruto S1")
print(f.show(beta, i), f.show(alternative, i), f.newtraits(i))
for q in sorted(options[i], key=lambda q: -q["pts"]):
    print(q["reg"], f.grade(q), q["parts"], q["rivals"])
```

Use `initialize(SNAPSHOT, landmine_share=.15)` or `python fingerprint.py --landmine-share .15` to test another maximum fraction of unusually low episodes. The default is .20. The peak search scores all eligible combinations and can be expensive on long series with many independent runs, especially with a one-episode minimum. The two historical calculators keep their original rules.

## Reproducing the historical reviews

The original verification run used Python 3.12.16.

### Recalculate and compare

```sh
python fingerprint.py --verify reference/Fingerprint-Review-3.html --sensitivity
```

This uses the source scores and metadata embedded in the Python file. No precomputed matches are read. To read the original ASCII tables directly, put the repository's Anime.txt in this folder and run the following command.

```sh
python fingerprint.py --anime Anime.txt --verify reference/Fingerprint-Review-3.html --sensitivity
```

The reference snapshot is [Anime.txt at ef13484](https://github.com/gitgudoizys/anime-review-claude22/blob/ef13484441c71456d2da1088b83249da187f99a3/Anime.txt). Its Git blob ID is 1b99afca7116789ab159858988f32a6c370d69fd. The copy of the input checked against GitHub main had the same blob ID. The archive uses the extracted rating and metadata fields so it can run offline without the full review database.

For new scores use `python fingerprint.py --anime Anime.txt --out updated`. The historic comparison assumes the same shows and is intended for the reference dataset. Multiple runs to the same destination replace the output files. Cached outputs under verified are never read as inputs.

## Results

The default output folder is fingerprint-results. The verified folder contains the original rerun using the raw database.

| File | Contents |
|---|---|
| matches.csv | Readable show comparison, traits and length alternatives |
| landmines.csv | Secondary Landmine episodes, inputs and points for each component |
| peak_exclusivity.csv | Peak selections, similarity, penalties and winners for all 22 settings |
| peak_candidates.csv | Every candidate combination with scores and the experiments that selected it |
| peak_variance.csv | Ratings, variance, movement and individual rival calculations |
| peak_map.md | Ten randomly sampled series plus Naruto, with all close alternatives in each experiment |
| fade_trials.csv | Late Fade components, population SDs, fit, trend and winners under each formula |
| declines.csv | Late Fade and Collapse splits, points and rejection reasons |
| peak_trials.csv | Current winners and peak regions under seven peak settings |
| full_results.json | Current results, source fields, statistics, Draft 1, structure, full trial, Review 3, and scenario details with unrounded scores |
| summary.json | Dataset counts, differences between rule versions and separate HTML mismatch count |
| recalculated_tables.json | The 11 reconstructed Review 3 table bodies in document order |
| comparison.json | Per-table counts and any cell discrepancies |
| sensitivity.json | All single ±0.25 edits within 0–10, summarized per show for Review 2 |
| replay.json | Cross-check against the archived modular code and both HTML files |

The standard run reproduced all 394 data cells in 102 rows of the 11 Review 3 tables. Header rows are excluded. Whitespace between words is collapsed and displayed strengths are compared at report precision. During development the example threshold read “0.00 or less” instead of “0 or less”. The final formatter uses the original display wording. No numeric value or classification changed.

There are 50 installments with 668 scores. Of these, 39 installments with 636 scores are eligible for primary and secondary analysis. Eleven have fewer than six scores. Review 2 has 86 primary matches and Review 3 has 84. Both have 74 individual secondary assignments. Four different winners between those two versions are expected. These are distinct from changes on rerunning the same version, of which there were none.

## Check the explanations

```sh
python check_examples.py
```

This checks the numerical examples in the Review 3 answers directly, including boundary cases, effects of removing each rule, competing matches, and alternative peak lengths. The report prose and quoted comments are editorial content. Editing the data alone will not rewrite those passages.

## Replay the historical modules

For this optional check use Python 3.12 with lxml. The original renderer was verified with lxml 6.1.1.

```sh
python -m pip install lxml==6.1.1
python replay.py
```

The replay creates a temporary working directory, derives the old intermediate files from source inputs, and runs the original modules. It compares unrounded results and their order for Draft 1, Review 2, all five Review 3 peak-length settings, quiet-only and restored-only comparisons, and individual trial traits. It checks the 1,234 sensitivity edits and rebuilds both HTML files under replay-results. The HTML check compares file contents after normalizing line endings. Running the same renderer is a reproducibility check. It cannot by itself establish that every formula is the right design choice.

The original folder preserves Python sources for the calculation chain and the report builders. Some filenames reflect internal development order. For example, web3.py renders the annotated Review 2 edition, while answers31.py renders Review 3. Use replay.py instead of running those modules individually. It supplies their intermediate files, uses the required stylesheet and draft excerpt, and skips system-specific PDF rendering. The standalone calculator replaces the original runtime source transformations with explicit Python options.

## Finding the formulas in fingerprint.py

- Section 1 parses the grid and maps arc boundaries and episode scene grades. The source parser draws on review_helper/database.py and review_helper/analysis.py in gitgudoizys/anime-review-claude22.
- Section 2 contains the draft pattern weights, statistics and qualifying splits.
- Section 3 contains the original traits and mean-based fallbacks.
- Sections 4–5 contain the revised peak finder, shooting star, landmine, sawtooth, dominance rules and secondary traits. The trial function defaults to Review 2. The review3 function preserves Review 3 and runset defaults to the current rules.
- Sections 6–7 compare HTML cells and export the results. The script exits with status 1 if any compared cell differs.
- Section 8 contains the parsed inputs. The first episode has index zero in internal lists. The report uses E01 for that episode. A split after E06 has b = 6.

In the JSON, the enclosing name is the trial display label. Some entries also retain an earlier internal rule name. The first entry wins even if a priority rule puts it ahead of a higher score. Fallback cases have no primary points. Historical percentages are rounded upward.
