# How the scores add up

[Design goals and complete vocabulary](README.md#what-the-declining-shapes-are-meant-to-capture) · [Current winners](current/matches.csv)

The examples use the embedded ratings. Strength describes a match to a shape, not a probability. The calculator keeps full precision except where a scoring band explicitly uses a rounded value.

## Landmine

The score is independent of episode order. Position determines the episode labels in the report. Every candidate is a cut between distinct sorted scores separated by at least 1.50. Ties stay together. Only the low tail can be marked. A provisional 20% maximum share replaces the previous internal-only and consecutive-length restrictions. This lets the first, last or adjacent episodes qualify and stops a low majority from being labeled a landmine. The detector keeps the strongest valid partition, preferring more dips on a tie.

| Maximum share | Matches in the snapshot |
|---|---:|
| 10% | 2 |
| 12.5% | 3 |
| 15% | 5 |
| 20% | 8 |
| 25% | 9 |

### Depth

Let M be the full installment mean, L the lowest remaining rating and d the average of the dips. The weighted gap is 0.65 × (M − d) + 0.35 × (L − d). This gives each dip equal weight. Earn 10 points for every point of weighted gap beyond 1.50, capped at 25. The separate qualification test still requires every dip to be 1.50 below L.

### Spread

Use population standard deviation before and after removing all dips. Divide the proportional drop in SD by the proportion of ratings removed. This ratio scales linearly from zero points at zero to 25 points at 3 or higher. Multiply by the retained percentage below. The base remains 45.

| Remaining SD | <0.80 | 0.80–<0.90 | 0.90–<1 | 1–<1.10 | 1.10–<1.20 | 1.20–<1.30 | ≥1.30 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kept | 100% | 90% | 75% | 60% | 45% | 35% | 20% |

Log Horizon S1 has M = 5.49, L = 4.25 and d = 2.50. The weighted gap is 2.556, earning 10.56. SD falls from 1.17788 to 0.81093, a drop of 31.15% for 8% removed. The ratio of 3.894 earns the maximum preliminary points. The remaining SD retains 90%, giving 22.50. Total strength is **78.06**.

For an example at the ceiling, try the following 12 ratings in any order.

```python
[7.5, 8, 7, 8.25, 7.75, 3, 8, 7.5, 7, 7.75, 8, 7.25]
```

The gap is 4.1625. Removing the 3 drops SD from 1.339 to 0.404. The season earns 45 + 25 + 25 = **95**. Changing just the 3 to 3.5 gives **91.90**. [Every qualifying installment](current/landmines.csv)

## Late Fade

The first and last quarters round to nearest with ties up, with at least two episodes each. The middle may trail the opening by at most 1.00. The ending must trail the middle by at least 0.75. At least two thirds must precede the split and at least two scores must follow. The first late score cannot exceed the preceding score or the median of the preceding three. At least two on each side, half the earlier group and two thirds of the later group must support the split. Earlier ratings must be at least 0.50 above the later mean to count. Later ratings must be at least 0.50 below the earlier mean to count.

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

### Why these three matches score as they do

| Installment | Break | Earlier → later | Drop points | Support | Consistency | Fit | With 45 base |
|---|---|---|---:|---:|---:|---:|---:|
| BlueLock S1 | After E19 | 8.184 → 6.800 | 11.250 | 5.471 | 6.743 | 1.529 | 69.99 |
| Haruhi S2 | After E11 | 6.341 → 5.250 | 15.750 | 0.859 | 0 | 0.898 | 62.51 |
| Sakamoto S1 | After E08 | 7.375 → 4.875 | 2.250 | 9.450 | 8.265 | 4.057 | 69.02 |

- BlueLock has 15/19 and 4/5 support. The weaker 78.95% earns 5.471. Opening and middle differ by 0.604, keeping about half of consistency. The 1.3842 gap rounds to 1.38, just inside the 11.25 band. This beats Heart Monitor by 0.10.
- Haruhi has 6/11 and 3/3 support. Its opening, middle and ending average 5.50, 7.125 and 5.1875. The elevated middle already costs the entire consistency award. The 1.091 drop after E11 lands in the best band because E11's low 5.00 is counted in the earlier section. Shooting Star wins at 89.60.
- Sakamoto gets 8/8 and 4/4 support. Its 2.50 drop earns little but explains 60.1% of the total variation. The opening and middle differ by only 0.458. The Collapse wins at 79.68.

The optional `runset(penalize_middle=True)` takes zero additional points through a middle lead of 1.25, then up to 10 at 2.25. Only Haruhi S2 changes, from 62.51 to 58.76. No winners change. This remains a sensitivity test.

## The Collapse

The split leaves at least two episodes on each side. More than a third of the installment must precede it. The earlier mean must exceed the later mean by at least 1.25. The first low episode must fall at least 1.25 from its immediate predecessor and 0.50 from the median of the preceding three. Reject any split with an earlier consecutive pair both at or below the later mean. Also reject a second post-break rating higher than the earlier mean minus 0.50. This immediate rebound check remains separate from support.

| Component | Calculation | Maximum |
|---|---|---:|
| Base | Qualifying split | 50 |
| Sustained decline | Earlier minus later mean, 1.25 to 3.00 | 15 |
| Initial crash | 7.5 from immediate fall over 1.25–3.50 plus 4.5 from median fall over 0.50–3.00 | 12 |
| Ending support | Average graded support of the ending | 11.25 |
| Abruptness | Smaller initial fall minus prior mean absolute movement, 0.50–1.50 | 6.75 |
| Opening and ending similarity | Subtract a symmetric penalty based on the first and last quarter means | −15 to 0 |

All ranges interpolate linearly with clamped endpoints. The strength ceiling is 95. In [the split table](current/declines.csv), the immediate and median points are subparts of combined crash points. Count the combined column once.

### Graded ending support

The old binary support gates on both sides have been removed for this shape. Only the ending contributes support. The cutoff is the earlier mean minus 0.50. Subtract this cutoff from the episode rating. Each ending episode gets 11.25 divided by the length of the ending, multiplied by the following fraction.

| Relative to cutoff | −4 or lower | −2 | 0 | +1 | +2 or higher |
|---|---:|---:|---:|---:|---:|
| Credit | 100% | 75% | 50% | 25% | 0% |

At a cutoff of 6.23, a 6.24 receives 49.75% and an 8.23 receives zero. No separate ending variance penalty applies.

The opening and ending comparison uses the same fixed first and last quarters as Late Fade, independent of the candidate split. Use the absolute difference, retaining 100% of 15 through 0.50, 80% at 0.75, 65% at 1.00, and zero at 2.00 or greater. The final endpoint is provisional. This discourages a strong middle followed by a return to the original level.

### Abruptness and overlap

An 8 to 6 fall is a two-point immediate drop. If the prior three-episode median is also 8, both initial measures give 2. In a series that normally moves 0.25 per episode the margin is 1.75, earning 6.75. In a series that normally moves 1.75 it is 0.25, earning zero. The initial crash credit is the same in both examples. Abruptness reuses the crash measurements and adds the prior movement comparison. The two components together can give 18.75 of 45 points above base.

### Worked examples

- Nabari after E20 has a 1.4042 gap and two 1.50 initial drops. Its normal earlier movement of 1.2105 leaves an abruptness margin of 0.2895, earning zero. The opening and ending differ by 1.2857, costing 6.964. The total is 50 + 1.321 + 2.633 + 6.776 + 0 − 6.964 = **53.77**. Late Fade starts two episodes earlier and wins at 77.77.
- Haruhi S2 loses all 15 because 5.50 and 5.1875 differ by just 0.3125. Its Collapse drops from 71.84 to **57.85**.
- Dandadan has two initial drops of 5.75, so both initial components saturate. It earns 50 + 11.667 + 12 + 8.594 + 6.75 = **89.01**. Heart Monitor wins by 0.77. No opening similarity penalty applies.
- Naruto S1 still fails after E29 and E30 because E01–02 already form a sufficiently low pair. The second split also fails the rebound test.

## Peak experiments

### Candidate selection

The original historical classifier evaluated complete runs above the floor and prioritized total surplus. It could never choose E01–02 from a qualifying E01–03 run. The current search scores **every eligible contiguous subrange**. Episodes omitted when trimming become ordinary outside episodes again, including when evaluating the valleys. Trimmed regions can qualify even when their full run failed. The previous tuning pass expanded detection from 18 to 31 installments.

- The floor is the lower of 7.50 and the season median. Every score in a peak must be strictly above it. Minimum length is 9% rounded to nearest with ties up and a minimum of one. A qualifying mean is at least the season mean plus 1.00. Total surplus over the floor must reach 1.50.
- Choose at most one window per above-floor run. Any pair of consecutive selected windows must have a valley averaging at least 1.00 below the weaker peak mean. A single peak must be internal and beat the stronger opening or ending quarter mean by at least 0.60. A pair cannot cover both endpoints simultaneously.
- For three or more peaks, rank the selected windows by surplus. Each extra window must be within 0.50 of the weaker of the top two means or higher and have at least half that weaker window's surplus.
- Score individual windows and compatible sets, including competing peak counts. Select the strongest final score, then greater coverage, then fewer peaks, then the first in chronological search order. All 12 runs consider the same 216 options. Only one peak pattern enters the ranking per installment. Nothing imposes a minimum final score on qualifying patterns.

### Points before exclusivity

| Component | Singular | Double | Triple or more |
|---|---:|---:|---:|
| Base | 45 | 50 | 50 |
| Height above mean | 15 on 0.75–2.50 | 7.5 on 0.75–2 | 13.5 on 0.75–2 |
| Lead over stronger end | 10 on 0.60–2.50 | — | — |
| Outside SD | 10 decreasing from 0.50 to 1.75 | — | — |
| Valley depth | — | 12.5 on 1–3 | 13.5 on 1–3 |
| Similarity across means | — | 7.5 decreasing from 0 to 2 | — |
| Peak count | — | — | 9 on 2–5 |
| Fraction covered | — | 5 on 10–50% | 9 on 15–60% |
| Height adjustment | −5 to 7.5 | −5 to 10 | −5 to 7.5 |
| Similarity within peaks | −3.5 to 7.5 | −3.5 to 7.5 | −3.5 to 7.5 |
| Final ceiling | 95 | 100 | 95 |

Height uses the weaker peak for pairs and median peak mean for three or more. Valley depth for multiple valleys uses their average. The **additional** height adjustment always uses the weakest peak mean. For its excess e above the required height, add min(adjustment ceiling, 5e) − max(0, 5 − 20e). Covering more than half the series costs another 10 points. Apply the final ceiling after deductions. The previous experimental comparison of peak mean to highest outside episode has been removed.

### Similarity

The Double Peak budget stays at 15. Move 2.5 points from the former 10-point comparison of means to the former 5-point within-peak component. For other peak counts, reserve 2.5 from the height adjustment ceiling because they have no between-peak reward. Each peak uses population standard deviation. Average within-peak points across all selected peaks, counting a singleton as zero. Add the between-peak points once. The JSON includes both pieces for auditing and a single combined similarity in the score.

| SD | 0 | 0.49 | 0.50 | 0.66 | 0.67 | 0.88 | 0.89 | ≥1.25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Points | 7.50 | 5 | 5 | 2.50 | 2.49 | −1 | −1.01 | −3.50 |

Use straight lines between anchors, including between hundredths. The final SD endpoint of 1.25 is provisional. A perfectly level multi-episode run earns 7.5. A single episode has no evidence of internal similarity.

Consider a second peak of three 8s. The first peak of two 9s earns 3.75 across means and 7.50 within, for 11.25. Adding a 6.5 brings the first mean closer to 8 but raises SD to 1.179. That reduces combined similarity to about 9.12. The remaining shape and exclusivity terms still participate in selection.

### Three base schedules

Each selected peak independently compares its minimum to each outside episode. Episodes in any selected peak are excluded. Use the gap between the peak minimum and the rival rating. Maximize the distance-adjusted cost per peak, then average those costs. All three schedules use the same distance scale.

| Gap | >1 | 1 | 0.75 | 0.50 | 0.25 | 0 | −0.50 | Below −0.50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Beta Version and D | 0 | 3 | 6 | 9 | 12 | 15 | 15 | 15 |
| C | 0 | 0 | 4 | 8 | 12 | 16 | 19 | 20 |

Beta uses the former A schedule. C keeps distinguishing a tie from an outsider that beats the weakest included episode. It also charges less when the peak is clearly stronger. For In/Spectre S1 with E06–07 held fixed, the E01–03 option leads E01–02 by 3.027 points before fees. Beta's costs of 9 versus 6 leave a 0.027 advantage. C's 8 versus 4 reverse the order, giving E01–02 a 0.973 advantage. C changes the selected regions for In/Spectre, Angel Beats! and Hajime no Ippo relative to Beta.

| Distance to nearest peak edge | ≤25% | 40% | 45% | 50% | 65% | 80% | 100% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Penalty retained | 100% | 80% | 65% | 60% | 45% | 30% | 20% |
| D relief applied | 0% | 30% | 37.5% | 45% | 60% | 80% | 100% |

Distance is the difference in episode indices divided by installment length. Interpolate between anchors. D considers a window of 24% of installment length centered on each rival, rounded to nearest, with any extra episode on the right and the window shifted inward at the ends. Exclude selected peaks from the mean. The peak minimum minus that mean unlocks 5 points of relief at 1.25, 10 at 1.75 and 15 at 2.30. Apply the distance fraction, stop at zero penalty, then choose the highest remaining cost. A distant episode can no longer soften a nearby rival's penalty.

### Three variations on each schedule

- **A1, C1, D1** multiply the original cost by 3 for an adjacent outsider, by 2 for other distances strictly below 25%, and otherwise use regular retention. Exactly 25% receives ordinary retention. Multiplication follows C's initial cap. A zero cost stays zero.
- **A2, C2, D2** extend the window through each nearby rival, including every intervening rating. At the same near distances use 50% retention when SD does not increase, rising linearly to 100% at an increase of 1.50. Distant rivals retain ordinary distance scaling. For a peak of two 10s, including 9.25 across two 6s gives SD 1.857 and retains 100%. Across two 8s it gives SD 0.90 and retains 80%. This tests the proposed direction literally. It makes a compatible outsider cheaper to leave out.
- **A3, C3, D3** keep ordinary distance scaling and assess the boundary separately. If the immediate neighbor remains above the run floor and including it still clears the mean cutoff, charge 15 for excluding it when SD rises by at most 0.50. Taper to zero by a rise of 0.75. Count only the stronger of the two edges per peak. This cost adds to the highest ordinary rival cost and cannot be relieved by distant context. This test can also penalize a boundary even if extending it would worsen the valley or another component. It is experimental.

### Measured results

Mean strengths cover the same 31 eligible peak matches. All runs search 216 complete combinations. Changed regions include changes of peak count relative to Beta.

| Setting | Mean peak strength | Changed regions | Peak winners | Naruto E12–19 | Naruto E16–19 | Vinland both full | Vinland both trimmed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Beta Version | 63.74 | 0 | 9 | 70.62 | 78.60 | 73.97 | 78.96 |
| A1 | 56.01 | 7 | 9 | 63.12 | 75.60 | 63.72 | 70.34 |
| A2 | 64.90 | 3 | 9 | 71.60 | 78.60 | 74.96 | 78.96 |
| A3 | 60.99 | 5 | 8 | 70.62 | 71.10 | 73.97 | 63.96 |
| C | 63.41 | 3 | 9 | 67.84 | 79.67 | 69.80 | 78.84 |
| C1 | 56.64 | 8 | 9 | 57.84 | 79.67 | 59.72 | 70.84 |
| C2 | 64.56 | 3 | 9 | 69.98 | 79.67 | 71.13 | 78.84 |
| C3 | 60.33 | 5 | 8 | 67.84 | 72.17 | 69.80 | 63.84 |
| D | 63.99 | 0 | 9 | 73.08 | 78.60 | 75.72 | 80.84 |
| D1 | 56.08 | 7 | 9 | 64.29 | 75.60 | 63.72 | 70.34 |
| D2 | 65.20 | 3 | 9 | 74.06 | 78.60 | 76.84 | 81.40 |
| D3 | 61.22 | 6 | 8 | 73.08 | 71.10 | 75.72 | 65.84 |

**Naruto S1** holds E27–29 fixed. A1 doubles the cost of E08 against E12–19 even though E11 scores only 4.25. C1 cannot penalize E15 against the four 10s because the gap is exactly 1. D3 charges 15 for leaving out E15, which is above the floor and raises SD by only 0.40 when included. Averaged across the two peaks this costs 7.50 points. The longer candidate instead gets relief on distant E08 against E27–29. It wins the peak comparison 73.08 to 71.10. Heart Monitor wins overall at 74.51.

**Vinland Saga S2** compares E08–10 + E21–23 against E09–10 + E22–23. The two omitted neighbors raise the SD by 0.354 and 0.374. Each earns the full boundary charge under the third variants. A1, C1 and D1 choose a different candidate entirely, Singular Peak E22–23. All third variants choose both full regions. Heart Monitor at 88.09 wins every run.

**Healing Magic S1** keeps E01–02 + E07–09 at 86.19 in all runs. Taking in E03 at 6.50 raises SD from 0.25 to 1.080, above the boundary taper, so the shorter peak is still defensible.

**Log Horizon S2** changes from Double Peak to Singular Peak E22–23 in every first and third variant. D3's extra boundary cost also lowers some weak candidates, including BlueLock S2 and Sakamoto by 15. No eligibility threshold has been added.

[Selected regions and winners](current/peak_exclusivity.csv) · [All candidate scores](current/peak_candidates.csv) · [Rival and boundary details](current/peak_variance.csv)
