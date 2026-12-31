# Anime fingerprints

Run `python fingerprint.py` with Python 3.10 or newer. It prints every change in winner since Review 3 and writes CSV and JSON files to `fingerprint-results/`. The [current results](current/matches.csv) and [peak experiments](current/peak_trials.csv) use the embedded ratings. No extra packages are required.

## Changes since Review 3

Seven of 39 eligible installments change winner. All 11 shorter entries keep their fallback. The old and new rules each produce 84 matches in total.

| Installment | Review 3 | Current | Deciding episodes |
|---|---|---|---|
| Erased S1 | Shooting Star 61.65 | Triple Peak 80.45 | E03, E06, E10 |
| Log Horizon S2 | Simply bad | Double Peak 53.86 | E01–03 and E22–23 |
| Nabari no Ou S1 | The Collapse 63.82 | Late Fade 66.45 | The strongest fade starts at E19 |
| Naruto S1 | Heart Monitor 74.51 | The Landmine 78.81 | E02, E11, E20, E31 |
| Next Senki Ehrgeiz S1 | Singular Peak 43.35 | Simply average | E09–11 average only 0.875 above the season mean |
| The Vampire Dies In No Time S1 | Singular Peak 43.97 | Simply average | E06–07 average 1.00 above the mean |
| Wistoria: Wand and Sword S1 | Simply average | Singular Peak 75.31 | E07 alone |

### Peaks

The minimum length is 9% of the installment rounded to the nearest episode, with ties rounded up and a minimum of one. That gives one for Wistoria (12 episodes) and three for Naruto S1 (35). Rounding 9% upward would require two and four. Naruto S1 now also matches Double Peak at E12–19 and E27–29 for 63.03 points.

A candidate is a maximal run of scores strictly above the lower of 7.50 and the season median. Its total surplus above that floor must reach 1.50. Its mean must now beat the season mean by at least 1.25, up from 0.75. The scoring scale is unchanged. Adjacent peaks need a valley averaging at least 1.00 below the weaker peak mean. A Singular Peak must be internal and beat both opening and ending quarter means by at least 0.60.

Wistoria averages 6.25. E01–02 average 7.125, clearing the old height requirement and the 1.50 surplus test. With single episodes enabled that gives Double Peak (50.06) alongside E07 at 8.75. The new cutoff of 7.50 leaves E07 alone. With a +1.00 cutoff the only winner that changes from the new default is The Vampire Dies, which keeps Singular Peak. Allowing single episodes at every length with +1.25 changes no winners.

### Other rules

- **The Collapse** still rejects earlier low pairs and immediate rebounds. The drop from the previous episode and the drop from the median of the previous three must each exceed the earlier mean absolute episode-to-episode change by at least 0.50. Nabari's 1.50 drop into E21 clears its usual movement of 1.21 by only 0.29, so it no longer blocks Late Fade.
- **The Landmine** allows multiple internal dips. Each consecutive dip can last up to 10% of the run, rounded down with a minimum of one episode. Every dip episode must be at least 1.50 below the lowest remaining score. Starting at 50 points, the mean gap earns up to 25 more as it rises from 1.50 to 4.00. Removing all dips, reconnecting the remaining episodes in order and recomputing mean absolute movement earns up to 25 more as the reduction rises from 0 to 0.50. Both scales are linear and capped. The highest scoring valid partition wins. Naruto S1 has a minimum gap of 1.75, an average gap of 2.3125 and movement falling from 1.647 to 1.233.
- **Shooting Star** retains the Review 3 requirement that each inside boundary beat its immediate outside neighbor by at least 0.50.
- **Heart Monitor** drops the quiet-half deduction. This alone changes no winners.

Run `python -m unittest` to test the current rules. After `initialize(SNAPSHOT)`, use `runset()` for current results and `review3()` for the archived calculation. To experiment, try `runset("1 ep")`, `runset("9% ceil")` or `runset(height=1.0)`.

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
