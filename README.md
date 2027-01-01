# Anime fingerprints

Run `python fingerprint.py` with Python 3.10 or newer. It prints every change in winner since Review 3 and writes CSV and JSON files to `fingerprint-results/`. The [current results](current/matches.csv), [Landmine breakdown](current/landmines.csv) and [peak experiments](current/peak_exclusivity.csv) use the embedded ratings. No extra packages are required.

## Current results

[Scoring guide and worked examples](SCORING.md) · [Four experiments](current/peak_exclusivity.csv) · [All candidate scores](current/peak_candidates.csv) · [Per-peak variance and rivals](current/peak_variance.csv) · [Collapse and Late Fade](current/declines.csv)

Experiment A is the default. All four experiments use the revised Late Fade and secondary Landmine rules. They agree on all 39 eligible winners. Seven differ from the [previous tuning pass](https://github.com/gitgudoizys/finerprinty/commit/71daeec9f66d0a251f4dab6fe4f8af87caa9756a). Ten differ from Review 3. The 11 shorter entries keep their fallback. There are 107 primary matches and 78 secondary assignments.

| Installment | Previous tuning pass | A | B | C | D |
|---|---|---|---:|---:|---:|
| BlueLock S1 | Heart Monitor 69.89 | Late Fade 69.99 | 69.99 | 69.99 | 69.99 |
| Healing Magic S1 | False Dawn 80.09 | Double Peak 87.10 | 87.75 | 87.10 | 87.10 |
| Meiji Gekken S1 | Second Wind 78.58 | Singular Peak 80.12 | 80.87 | 80.12 | 80.12 |
| Metallic Rouge S1 | Simply good | Double Peak 54.26 | 52.42 | 54.85 | 54.26 |
| Naruto S1 | Heart Monitor 74.51 | Double Peak 78.64 | 75.27 | 79.70 | 79.14 |
| Next Senki Ehrgeiz S1 | Simply average | Singular Peak 44.86 | 41.16 | 44.86 | 44.86 |
| Takt op.Destiny S1 | Final Boss 83.22 | Double Peak 84.06 | 84.86 | 84.06 | 84.06 |

### Peaks

Each experiment scores all eligible subranges and combinations from separate above-floor runs. It keeps the single strongest peak pattern per installment. A uses variance and distance, B adds positive exclusivity, C substitutes the revised penalty schedule, and D softens isolated rivals using a local average. See [the four experiments](SCORING.md#peak-experiments) for the exact choices. Eligibility and scoring are separate. A weak peak can win by default when nothing else qualifies.

Run `python -m unittest` to test the current rules. In Python, use the following to inspect results.

```python
import fingerprint as f

f.initialize(f.SNAPSHOT)
options = {}
current = f.runset(candidates=options)
previous = f.runset(experiment="prior")  # previous primary classifier
weighted = f.runset(experiment="B")
penalties = f.runset(experiment="C")
context = f.runset(experiment="D")
no_bonus = f.runset(uniformity=0)
i = next(i for i in f.order if f.short(i) == "Naruto S1")
print(f.show(current, i), f.newtraits(i))
for q in sorted(options[i], key=lambda q: -q["pts"]):
    print(q["reg"], f.grade(q), q["parts"], q["rivals"])
```

The 9% minimum rounds to nearest with ties up. Other settings include `runset("1 ep")`, `runset("9% ceil")` and `runset(height=1.25)`. The search is exhaustive and can be expensive on long series with many independent runs, especially with a one-episode minimum. The historical calculators use the original peak finder. Use `review3()` and `newtraits(i, revised=False)` for that archive.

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
| peak_exclusivity.csv | Previous and A–D peaks, penalties, winners and uniformity sensitivity |
| peak_candidates.csv | Every candidate combination with scores and selection flags |
| peak_variance.csv | Ratings, variance, movement and individual rival calculations |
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
