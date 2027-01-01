# How the scores add up

These calculations use the embedded ratings. Strength measures fit to a pattern. Scores use full precision except where a rule specifies a band. For any linear scale below, values at or below the low endpoint earn zero, values at or above the high endpoint earn full credit, and intermediate values earn the corresponding fraction.

## Landmine

Each dip must be internal and followed by a recovery. A consecutive dip may last up to 10% of the installment rounded down, with a minimum allowance of one episode. Every dip episode must be at least **1.50 below** the lowest remaining score. The detector tries all qualifying partitions by score and keeps the strongest, breaking ties in favor of more dip episodes.

The secondary score starts at **45**. Depth earns 10 points per point of mean separation beyond 1.50, up to 25. Haruhi S1 has E12 at 3.00 against E09 at 4.50. The movie has E05 at 6.00 against E01 and E07 at 7.50. Each gap is exactly 1.50, so both qualify with zero *extra* depth. Naruto's four dips average 3.6875. The remaining minimum is 6, earning 10 × (6 − 3.6875 − 1.50) = 8.125.

Movement is the mean absolute change between consecutive ratings. Remove all dips at once and reconnect the remaining ratings in order. With movement A before and B after, and fraction p removed, calculate (1 − B/A)/p. A result of 3 earns 25 preliminary points. Scale linearly from zero and cap at 25. Zero starting movement or a negative drop earns zero.

| Remaining movement B | Below 0.80 | 0.80–<0.90 | 0.90–<1 | 1–<1.10 | 1.10–<1.20 | 1.20–<1.30 | ≥1.30 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Retention | 100% | 90% | 75% | 60% | 45% | 35% | 20% |

| Installment | Fraction cut | A → B | Preliminary | Kept | Movement pts | Depth | Total | If using SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Haruhi S1 | 1/14 | 1.827 → 1.563 | 16.886 | 20% | 3.377 | 0 | 48.38 | 52.52 |
| Haruhi Movie 1 | 1/7 | 1.417 → 0.900 | 21.275 | 75% | 15.956 | 0 | 60.96 | 62.61 |
| Log Horizon S1 | 2/25 | 1.052 → 0.966 | 8.532 | 75% | 6.399 | 2.50 | 53.90 | 70.00 |
| Naruto S1 | 4/35 | 1.647 → 1.233 | 18.316 | 35% | 6.411 | 8.125 | 59.54 | 56.88 |

Log Horizon S1 illustrates why the statistic matters. Its 25 scores have population standard deviation 1.177879, or **1.18**. Their 24 successive absolute changes sum to 25.25, giving **1.052083**. Removing E22–23 drops the SD to 0.810931 (−31.15%) and movement to 21.25/22 (−8.19%). The dips stand out more in the distribution of scores than in the total change between adjacent episodes. Shuffling the episodes could change movement while leaving SD identical. The last column uses SD throughout the calculation on the same dips for comparison. The classifier uses movement. [Full results](current/landmines.csv)

## Late Fade

The first and last quarters round to nearest with ties up, with at least two episodes each. The middle may trail the opening by at most 1.00. The ending must trail the middle by at least 0.75. At least two thirds must precede the split and at least two scores must follow. The first late score cannot exceed the preceding score or the median of the preceding three. The same episode support requirements as Collapse apply.

The minimum decline is now 0.75 so all seven bands are reachable. Check eligibility at full precision, then round the difference between the group means to the nearest hundredth with ties up to select a band.

| Drop | 0.75–0.93 | 0.94–1.16 | 1.17–1.39 | 1.40–1.66 | 1.67–1.89 | 1.90–2.40 | ≥2.41 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Points | 9.50 | 15.75 | 11.25 | 7.25 | 5 | 3 | 2.25 |

For Nabari the opening, middle and final means are 6.7143, 6.8125 and 5.4286. The split after E18 separates a mean of 6.8194 from 5.5000. Earlier support is 16/18. Later support is 7/8. The smaller share is 87.5%.

| Component | Calculation | Points |
|---|---|---:|
| Base | Eligible split | 45 |
| Drop | 1.31944 rounds to 1.32 | 11.25 |
| Support | 9.45 × (0.875 − 0.50) / 0.50 | 7.0875 |
| Opening and middle agreement | 13.05 × (1 − 0.098214 / 1.25) | 12.0246 |
| Fit | 6.75 × 0.357210 | 2.4112 |
| Total | E19 starts the fade | **77.77** |

The splits after E19 and E20 earn 77.35 and 72.85. The latter drop is 1.4042, just into the 7.25-point band. BlueLock S1 changes winner by about 0.10 points. Its drop after E19 is 1.3842. An increase to 1.395 would cost four drop points with other terms fixed.

### Perfect fit

Fit is 1 − (sum of squared deviations from each side's own mean) / (sum of squared deviations from the overall mean). For Nabari the break explains 9.6421 of 26.9928, or 35.72%. The maximum 6.75 needs zero variation **within each side** and different levels across the split. Nine 8s followed by three 7s earn all 6.75 and a perfect 90 overall. A constant 12-episode run has no decline and cannot qualify. Exact fit rewards a discrete step. A smooth decline leaves residual variation on both sides.

## The Collapse

The calculator evaluates every possible split leaving at least two episodes on each side. Let b be the number before the split, n the season length, U the earlier mean, V the later mean, and L the first rating after the split.

### Qualification

1. More than one third of the installment must precede the break. U − V must reach 1.25.
2. The immediately preceding score minus L must reach 1.25. The median of the previous three scores minus L must reach 0.50. This checks whether one unusually high score created the apparent cliff.
3. Count earlier scores ≥ V + 0.50 and later scores ≤ U − 0.50. At least two on each side must qualify, including at least half of the earlier group and two thirds of the later group. Support P is the smaller share.
4. Reject if any consecutive pair before the break both scored at or below V. Reject if the **second** score after the split is above U − 0.50. A tie at that rebound threshold passes.

The earlier recovered-crash deduction is disabled in the current classifier. A low abruptness margin costs only that component. A qualifying Collapse and a Late Fade can compete. The program keeps the highest scoring split for each shape.

### Scoring

Start with 50. Each row scales linearly between its two endpoints. The total ceiling is 95.

| Term | From | To | Maximum | What it tests |
|---|---:|---:|---:|---|
| Mean gap U − V | 1.25 | 3 | 11.25 | Sustained level change |
| Immediate drop J | 1.25 | 3.50 | 6.75 | Cliff from the previous episode |
| Median drop D | 0.50 | 3 | 9 | Cliff from the local baseline |
| Support P | 50% | 100% | 11.25 | How much of both sides agrees |
| Abruptness min(J,D) − earlier movement | 0.50 | 1.50 | 6.75 | Surprise relative to normal changes |

### Nabari after E20

E01–20 average 6.7375. E21–26 average 5.3333. E20 scores 6.00, and the median of E18–20 (6.50, 6.00, 6.00) is 6.00. E21 falls to 4.50. E22 at 4.75 is safely below the rebound limit of 6.2375. The earlier low scores E03 and E05 at 5.25 are separated by E04 at 7.00. They do not form a low pair.

- Earlier support requires 5.8333 or higher. E03 and E05 miss, leaving 18/20.
- Later support requires 6.2375 or lower. Only E25 misses, leaving 5/6.
- Use the smaller of 90% and 83.33%. The first 19 absolute changes sum to 23, giving movement 1.210526.

| Component | Calculation | Points |
|---|---|---:|
| Mean gap | 11.25 × (1.404167 − 1.25) / 1.75 | 0.9911 |
| Immediate | 6.75 × (1.50 − 1.25) / 2.25 | 0.7500 |
| Median | 9 × (1.50 − 0.50) / 2.50 | 3.6000 |
| Support | 11.25 × (5/6 − 0.50) / 0.50 | 7.5000 |
| Abruptness | 1.50 − 1.210526 = 0.289474, below 0.50 | 0 |
| With base | 50 + 12.8411 | **62.84** |

E19 already scores 6.00, down from 6.50. That earlier split wins Late Fade. Its small immediate drop cannot qualify as a Collapse. The two shapes therefore locate different moments in the decline.

### Other examples

Log Horizon S1 after E21 has a 1.9970 mean gap, an immediate fall from 6 to 2.75 and a median fall from 5.50 to 2.75. Earlier movement is 0.8875, so the margin of 1.8625 earns full credit. All 21 earlier episodes and three of four later episodes support the break. The total is 50 + 4.8023 + 6 + 8.1 + 5.625 + 6.75 = **81.28**. The recovery to 6 at E25 hurts support, but E23 was only 2.25 and passed the immediate rebound check.

Naruto S1 has plausible breaks after E29 and E30. Their later means are 6.2083 and 6.2000. E01 and E02 at 6.00 and 3.50 are already a low pair under either mean. After E30 there is a second failure because E32 at 7.75 exceeds the rebound threshold of 7.0417. Neither break reaches the ranking.

Sakamoto illustrates why all splits are scored. The 2.643 decline after E07 is larger than the 2.50 decline after E08. The latter has a much larger median drop (3.50 versus 2.25) and a stronger abruptness bonus. Its 84.88 beats 78.94. [Every qualifying split and both rejection checks](current/declines.csv)

## Peak experiments

### Candidate selection

The previous classifier evaluated complete runs above the floor and prioritized total surplus. It could never choose E01–02 from a qualifying E01–03 run. The current search scores **every eligible contiguous subrange**. Episodes omitted when trimming become ordinary outside episodes again, including when evaluating the valleys. Trimmed regions can qualify even when their full run failed. This expands detection from 18 to 31 installments.

- The floor is the lower of 7.50 and the season median. Every score in a peak must be strictly above it. Minimum length is 9% rounded to nearest with ties up and a minimum of one. A qualifying mean is at least the season mean plus 1.00. Total surplus over the floor must reach 1.50.
- Choose at most one window per above-floor run. Any pair of consecutive selected windows must have a valley averaging at least 1.00 below the weaker peak mean. A single peak must be internal and beat the stronger opening or ending quarter mean by at least 0.60. A pair cannot cover both endpoints simultaneously.
- For three or more peaks, rank the selected windows by surplus. Each extra window must be within 0.50 of the weaker of the top two means or higher and have at least half that weaker window's surplus.
- Score individual windows and compatible sets, including competing peak counts. Select the strongest final score, then greater coverage, then fewer peaks, then the first in chronological search order. All four runs consider the same 216 options. Only one peak pattern enters the ranking per installment. Nothing imposes a minimum final score on qualifying patterns.

### Points before exclusivity

| Component | Singular | Double | Triple or more |
|---|---:|---:|---:|
| Base | 45 | 50 | 50 |
| Height above mean | 15 on 0.75–2.50 | 7.5 on 0.75–2 | 13.5 on 0.75–2 |
| Lead over stronger end | 10 on 0.60–2.50 | — | — |
| Outside SD | 10 decreasing from 0.50 to 1.75 | — | — |
| Valley depth | — | 12.5 on 1–3 | 13.5 on 1–3 |
| Difference between peak means | — | 10 decreasing from 0 to 2 | — |
| Peak count | — | — | 9 on 2–5 |
| Fraction covered | — | 5 on 10–50% | 9 on 15–60% |
| Height adjustment | −5 to 10 | −5 to 10 | −5 to 10 |
| Uniformity | 0–5 | 0–5 | 0–5 |
| Final ceiling | 95 | 100 | 95 |

Height uses the weaker peak for pairs and median peak mean for three or more. Valley depth for multiple valleys uses their average. The **additional** height adjustment always uses the weakest peak mean. For its excess e above the required height, add min(10, 5e) − max(0, 5 − 20e). Covering more than half the series costs another 10 points. Apply the final ceiling after deductions. The previous experimental comparison of peak mean to highest outside episode has been removed.

### Uniformity calibration

The prior 18 matches contain 28 individual peaks, four of which have one episode. The 24 multi-episode peaks give the following distribution using population variance and inclusive quartiles.

| Minimum | Lower quartile | Median | Upper quartile | Maximum |
|---:|---:|---:|---:|---:|
| 0.000 | 0.125 | 0.292 | 0.563 | 1.480 |

Use a trial ceiling of five points. Award the full amount through 0.125 variance and decrease linearly to zero at 0.5625. Average across the selected peaks, counting a singleton as zero credit because it supplies no evidence about consistency. The thresholds stay fixed when testing new candidates. Variance ignores order, so alternating highs and lows and a steady rise with the same scores can tie. [The variance table](current/peak_variance.csv) also shows average movement for comparison. Filter Run to **prior** to see the original sample.

### A · Distance and independent rivals

For each selected peak, compare its lowest episode to every episode outside **all** selected peaks. Set g to the inside low minus the outside score. The penalty is 0 for g > 1, 3 at exactly 1, then increases linearly to 15 at a tie and stays at 15 for stronger outsiders.

Distance is the episode index difference to the nearest edge of the peak divided by the installment length. One step in ten episodes is 10%. Interpolate linearly between the following points. The explicit 45% example is an additional anchor. The neighboring 40% and 50% anchors on their own would imply 70% there.

| Distance | ≤25% | 40% | 45% | 50% | 65% | 80% | 100% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Retention | 100% | 80% | 65% | 60% | 45% | 30% | 20% |

At 51% the factor is 59%. Multiply each penalty by its own retention and keep the largest product per peak. A nearby rating can cost more than a higher distant one. Average the per-peak costs to keep the same maximum for one or many peaks. No other peak's episodes can act as rivals.

### B · More weight on exclusivity

Reduce the base by 10% and the other scoring weights by 5%, including the height adjustment and uniformity. The unconditional coverage fee and the distance penalty are unchanged. Since the previous classifier removed all positive exclusivity credit, the new pool starts at zero. The pool equals 10% of the base plus 5% of the other positive maxima, before the final score cap.

| Pattern | New base | Other maxima before reduction | Available exclusivity |
|---|---:|---:|---:|
| Singular | 40.50 | 50 | 7.00 |
| Double | 45.00 | 50 | 7.50 |
| Triple or more | 45.00 | 60 | 8.00 |

Earn pool × (1 − A penalty / 15) in addition to keeping the original deduction. This deliberately counts the same evidence twice. For Naruto, the pool awards 7.50 × (1 − 8.0714/15) = 3.4643. Its total is 45 + 0.95 × 36.7123 + 3.4643 − 8.0714 = **75.27**.

### C · Different penalty schedule

Use A's weights. Substitute the following costs before distance scaling. Interpolate between −0.50 and +1.00, and apply the requested maximum of 20 to the nominal 22 below −0.50.

| Gap | ≥1 | 0.75 | 0.50 | 0.25 | 0 | −0.50 | Below −0.50 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cost | 0 | 4 | 8 | 12 | 16 | 19 | 20 |

The result is more lenient when the inside low leads by more than 0.25, equal at 0.25, and stricter when it leads by less or trails. At a lead above 1 both systems charge zero.

### D · Local context

Start from A. For each peak, find the highest outside episode, breaking ties by proximity and then earlier episode. Its identity can differ from the distance-weighted rival. Center a window of 24% of the series length, rounded to nearest with ties up. Use the extra episode on the right for even widths and slide the window inward at the ends. Exclude selected peak scores from the window mean so they cannot inflate their own rivals. The trace reports the actual count averaged.

Subtract that mean from the peak minimum. Allow 5 points of relief at 1.25, 10 at 1.75, and 15 at 2.30 or higher. Multiply by the reversed six retention levels below, interpolated between anchors. Subtract from the corresponding peak's A cost and stop at zero. Then average the resulting costs.

| Distance to window center | ≤25% | 40% | 50% | 65% | 80% | 100% |
|---|---:|---:|---:|---:|---:|---:|
| Fraction of relief | 20% | 30% | 45% | 60% | 80% | 100% |

For Dandadan, E07 and E09 are both 10. E08–10 scores 8, 10 and 4.25, averaging 7.4167. The gap of 2.5833 unlocks 15 points of relief, but the distance is only 2/12. The retained relief is 15 × 20% = 3, reducing the penalty from 15 to 12.

### Results

Each run searches again after its scoring changes. Means below cover the 31 selected peak matches, including non-winners. The comparison against A holds the set of installments fixed.

| Run | Single / double / triple | Mean score | Mean fee | Higher / lower / tied vs A | Different regions vs A | Peak winners |
|---|---|---:|---:|---|---:|---:|
| A | 14 / 16 / 1 | 63.96 | 8.39 | — | — | 10 |
| B | 16 / 14 / 1 | 61.39 | 7.70 | 6 / 25 / 0 | 5 | 10 |
| C | 15 / 15 / 1 | 63.56 | 8.23 | 13 / 10 / 8 | 4 | 10 |
| D | 14 / 16 / 1 | 64.56 | 7.67 | 11 / 0 / 20 | 1 | 10 |

The previous classifier found 18 matches, four winners. A retains all 18 and changes the selected regions for 11. Of the 13 new matches, Meiji Gekken, Metallic Rouge, Next Senki and Takt op.Destiny win. Healing Magic and Naruto S1 were already matched and move to first place. BlueLock S1 changes for a separate reason, Late Fade.

- B switches Angel Beats! and Vinland Saga S2 to Singular Peak. Hajime no Ippo, In/Spectre and Spice and Wolf S1 change boundaries. Naruto S2 loses the most at 6.50 points. All six zero-penalty matches gain points.
- C switches Angel Beats! to Singular Peak, lengthens BlueLock's second peak and trims Hajime no Ippo and In/Spectre. Haruhi S2 gains 2.00. Nabari and Naruto S2 and S3 each lose 5.00.
- D only changes the chosen boundaries for In/Spectre. Vinland Saga S2 gains 3.94, Goblin Slayer S2 gains 3.25 and Dandadan gains 3.00. Even the largest boost leaves Vinland Saga S2 at 82.60 behind Heart Monitor at 88.09.

### Healing Magic S1

Hold E07–09 fixed at 8.00, 8.00, 8.75. In the old E01–03 first peak, the 6.50 ending faces E10 at 6.25. The original deduction was 12. In A the distance is 7/13, so the cost is 6.7385. The second peak has no fee. The average deduction is 3.3692.

Trimming E03 leaves 9.00 and 8.50. The strongest outsider becomes E03 itself, now at least 1.50 below both minima. Both costs vanish. Variance falls from 1.1667 to 0.0625, and the other peak has variance 0.125. Both get all five uniformity points.

| First peak | Valley | Similarity | Height | Coverage | Adjustment | Uniformity | Penalty | A with base 50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E01–03 | 12.50 | 8.75 | 4.27 | 4.52 | 2.31 | 2.50 | 3.37 | 81.48 |
| E01–02 | 11.72 | 7.50 | 5.77 | 3.56 | 3.56 | 5.00 | 0 | **87.10** |

### Naruto S1

All four runs choose E16–19 and E27–29 from 38 candidates. E16–19 are four 10s. E27–29 average 9.4167 and have variance 0.1806. The average uniformity credit is (5 + 4.3651)/2 = 4.6825.

| First peak | Valley | Similarity | Height | Coverage | Adjustment | Uniformity | Penalty | A with base 50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E12–19 | 9.63 | 9.01 | 6.71 | 2.68 | 4.34 | 2.18 | 11.68 | 72.88 |
| E16–19 | 10.86 | 7.08 | 7.50 | 1.25 | 5.33 | 4.68 | 8.07 | **78.64** |

For E16–19, E15 at 9.00 trails the minimum by 1.00, costing 3. For E27–29, E15 ties the minimum and retains 87.619% at distance 12/35, costing 13.1429. The mean is 8.0714. E15–19 would have a higher subtotal of 87.87 versus 86.71 but loses 12.86 and finishes at 75.01.

| Uniformity ceiling | A | B | C | D |
|---|---:|---:|---:|---:|
| 0 | 73.96 | 70.71 | 75.02 | 74.46 |
| 2.5 | 76.30 | 72.99 | 77.36 | 76.80 |
| 5 | 78.64 | 75.27 | 79.70 | 79.14 |

Heart Monitor is 74.51. Naruto is the only installment whose winner changes across the tested uniformity weights. Healing Magic stays above False Dawn's 80.09 in every run even with zero uniformity points.

[All selected scores and weights](current/peak_exclusivity.csv) · [All 216 candidates](current/peak_candidates.csv) · [Individual peak and context calculations](current/peak_variance.csv)
