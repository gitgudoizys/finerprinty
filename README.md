# Anime fingerprints

Run `python fingerprint.py` with Python 3.10 or newer. It prints every change in winner since Review 3 and writes CSV and JSON files to `fingerprint-results/`. The [current results](current/matches.csv), [Landmine breakdown](current/landmines.csv) and [peak experiments](current/peak_trials.csv) use the embedded ratings. No extra packages are required.

## Current results

Two winners changed since the [first tuning pass](https://github.com/gitgudoizys/finerprinty/tree/70558f3803d49d4470c48465f590ac2ff5ad40a4). Naruto S1 moves from The Landmine to Heart Monitor (74.51). The Vampire Dies In No Time S1 moves from Simply average to Singular Peak (38.97).

Five of 39 eligible installments now differ from Review 3. All 11 shorter entries keep their fallback. There are 94 primary matches and 78 secondary assignments.

| Installment | Review 3 | Current | Deciding episodes |
|---|---|---|---|
| Erased S1 | Shooting Star 61.65 | Triple Peak 85.83 | E03, E06, E10 |
| Log Horizon S2 | Simply bad | Double Peak 56.28 | E01–03 and E22–23 |
| Nabari no Ou S1 | The Collapse 63.82 | Late Fade 66.45 | The strongest fade starts at E19 |
| Next Senki Ehrgeiz S1 | Singular Peak 43.35 | Simply average | E09–11 average only 0.875 above the season mean |
| Wistoria: Wand and Sword S1 | Simply average | Singular Peak 82.81 | E07 alone |

### The Landmine

The Landmine is a secondary trait. Its old score remains available for analysis and never enters the current primary ranking. The detector allows repeated internal dips, each lasting at most 10% of the installment rounded down with a minimum of one episode. Every dip episode must be at least 1.50 below the lowest remaining score. The detector tries every valid separation and keeps the highest scoring one, breaking ties by the number of dip episodes.

Let G be the lowest remaining score minus the **mean** of the dip episodes. Movement is the sum of absolute changes between consecutive episodes divided by the number of transitions. Remove all dips together, reconnect the remaining scores in order, and subtract their movement from the original movement to get D.

- Start with 50 points.
- Depth adds `clamp(10 × (G − 1.50), 0, 25)`.
- Volatility adds `clamp(50 × D, 0, 25)`.

| Installment | Dips | G | Movement before → after | Depth points | Volatility points | Total |
|---|---|---:|---:|---:|---:|---:|
| Haruhi Suzumiya S1 | E12 | 1.50 | 1.8269 → 1.5625 | 0 | 13.221 | 63.22 |
| Haruhi Suzumiya Movie 1 | E05 | 1.50 | 1.4167 → 0.9000 | 0 | 25 | 75.00 |
| Log Horizon S1 | E22–23 | 1.75 | 1.0521 → 0.9659 | 2.5 | 4.309 | 56.81 |
| Naruto S1 | E02, E11, E20, E31 | 2.3125 | 1.6471 → 1.2333 | 8.125 | 20.686 | 78.81 |

Naruto's dips score 3.50, 4.25, 3.00 and 4.00. Their mean is 3.6875 and the remaining minimum is 6.00. Movement falls from 56/34 to 37/30. That removes 25.1% of the movement but earns 82.7% of the volatility points because full credit takes an absolute drop of 0.50. Repetition carries no separate bonus.

### Peaks

The minimum length is 9% of the installment rounded to the nearest episode, with ties rounded up and a minimum of one. That gives one for Wistoria (12 episodes) and three for Naruto S1 (35).

A candidate is a maximal run of scores strictly above the lower of 7.50 and the season median. Its total surplus above that floor must reach 1.50. Its mean must beat the season mean by at least 1.00. Adjacent peaks need a valley averaging at least 1.00 below the weaker peak mean. A Singular Peak must be internal and beat both opening and ending quarter means by at least 0.60.

The weakest selected peak determines the extra points for height. Let E be its mean minus the season mean minus the required height. The existing score gets an adjustment of `min(10, 5 × E) − max(0, 5 − 20 × E)` for E ≥ 0. The original score ceilings still apply. For a Double Peak, only the two selected peaks count toward this adjustment.

| Weakest peak above season mean | +1.00 | +1.25 | +1.50 | +2.00 | +2.50 | +3.00 or more |
|---|---:|---:|---:|---:|---:|---:|
| Adjustment at default settings | −5 | +1.25 | +2.50 | +5 | +7.50 | +10 |

Wistoria averages 6.25. E01–02 average 7.125 and miss the cutoff of 7.25. E07 at 8.75 qualifies alone. Naruto S1 matches Double Peak at E12–19 and E27–29 for 67.37 points.

### Other rules

- **The Collapse** still rejects earlier low pairs and immediate rebounds. Compare the first low episode to the preceding episode and to the median of the preceding three. Subtract the earlier mean absolute movement from the smaller drop. This margin earns 0 points through 0.50, then rises linearly to 6.75 at 1.50. This replaces the old abruptness component. Eligibility is independent of the margin, and Late Fade can compete on points. Nabari's 0.29 margin earns no bonus. Late Fade wins 66.45 to 62.84.
- **Shooting Star** retains the Review 3 requirement that each inside boundary beat its immediate outside neighbor by at least 0.50.
- **Heart Monitor** drops the quiet-half deduction. This alone changes no winners.

Run `python -m unittest` to test the current rules. After `initialize(SNAPSHOT)`, use `runset()` and `newtraits(i)` for current results. Use `review3()` and `newtraits(i, revised=False)` for the archive. To experiment, try `runset("1 ep")`, `runset("9% ceil")` or `runset(height=1.25)`.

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
