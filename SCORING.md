# How the scores add up

[Design goals and complete vocabulary](README.md#what-the-declining-shapes-are-meant-to-capture) · [Current winners](current/matches.csv)

The examples use the embedded ratings. Strength measures how closely the ratings match a shape. The calculator keeps full precision except where a scoring band explicitly uses a rounded value.

## Landmine

The Landmine is a secondary trait. Every candidate is a cut between sorted scores separated by at least 1.50. Ties stay together. Only the low tail can be marked and it can cover up to 20% of the installment by default. Keep the strongest valid partition, preferring more dips on a tie.

Every run of dips must have a non-dip immediately before and after it. The separation rule already guarantees that both neighbors beat every dip by at least 1.50. This excludes In/Spectre S2 E01–02 and Hajime no Ippo S1 E12–13. Six matches remain.

Depth and spread still ignore order. If any two dips touch, apply one penalty using the share of **all** dips. Leave the unspecified interval between 10% and 11% free. Separate dips never incur this fee.

| Share of all episodes marked as dips | Penalty | Examples |
|---|---:|---|
| Below 11% | 0 | Log Horizon S1 E22–23, 8%, unchanged at 78.06 |
| 11% to below 16% | 10 | BlueLock S2 E05–06 goes from 66.50 to 56.50. Oregairu S1 E03–04 goes from 80.38 to 70.38. |
| 16% through 20% | 15 | No current example. Two adjacent dips in 12 episodes would qualify. |

Naruto S1 has four separate dips at E02, E11, E20 and E31. Its 11.43% share leaves the score at 65.65.

### Depth

Let M be the full installment mean, L the lowest remaining rating and d the average of the dips. The weighted gap is 0.65 × (M − d) + 0.35 × (L − d). This gives each dip equal weight. Earn 10 points for every point of weighted gap beyond 1.50, capped at 25. The separate qualification test still requires every dip to be 1.50 below L.

### Spread

Use population standard deviation before and after removing all dips. Divide the proportional drop in SD by the proportion of ratings removed. This ratio scales linearly from zero points at zero to 25 points at 3 or higher. Multiply by the retained percentage below. The base remains 45.

| Remaining SD | <0.80 | 0.80–<0.90 | 0.90–<1 | 1–<1.10 | 1.10–<1.20 | 1.20–<1.30 | ≥1.30 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kept | 100% | 90% | 75% | 60% | 45% | 35% | 20% |

Log Horizon S1 has M = 5.49, L = 4.25 and d = 2.50. The weighted gap is 2.556, earning 10.56. SD falls from 1.17788 to 0.81093, a drop of 31.15% for 8% removed. The ratio of 3.894 earns the maximum preliminary points. The remaining SD retains 90%, giving 22.50. Total strength is **78.06**.

For an example at the ceiling, try the following 12 ratings with the 3 anywhere except the first or last episode.

```python
[7.5, 8, 7, 8.25, 7.75, 3, 8, 7.5, 7, 7.75, 8, 7.25]
```

The gap is 4.1625. Removing the 3 drops SD from 1.339 to 0.404. The season earns 45 + 25 + 25 = **95**. Changing just the 3 to 3.5 gives **91.90**. [Every qualifying installment](current/landmines.csv)

## Late Fade and Long Goodbye

Both rules divide the installment into an opening quarter, the middle and an ending quarter. Round the quarter length to the nearest whole episode with ties up and a minimum of two. The two rules ask different questions.

| Check | Long Goodbye | Late Fade |
|---|---|---|
| Timing | Look for a decline throughout the installment | Look for a break after at least two thirds, leaving two or more episodes |
| Quarter means | Opening minus ending must exceed 1.33. Each leg must contribute at least 15% of that difference. | The middle can trail the opening by up to 1.00. The ending must trail the middle by at least 0.75. A middle above the opening is allowed. |
| Trend | Correlation of episode number with rating must be −0.45 or lower | No required correlation |
| Step change | Veto a particularly convincing step to a later plateau | Reward a split that explains a large share of the variation |
| Local variation | No direct limit on SD or episode-to-episode movement | No direct limit on SD or movement. Fit and support respond to the dispersion indirectly. |

**Long Goodbye** scores 35 base plus up to 22.5 for the opening-to-ending drop (0.75–3), 17.5 for the absolute correlation (0.45–1) and 10 for balance. Balance is twice the smaller of the two declines divided by their sum. A balanced decline gets all ten points. The same trend test with a 0.75–1.33 overall drop gives Gentle Fade.

The plateau veto tests every downward split with at least two earlier and four later episodes. If the two halves of the later group differ in mean by less than 0.25 and the split explains at least ten percentage points more variation than the straight trend, it disqualifies Long Goodbye. The second half takes the extra episode for odd lengths. Sakamoto passes the trend tests but a split after E06 explains 63.19% against 52.78% for the straight trend. Its Late Fade comparison uses a separate split after E08.

**Late Fade** requires at least 0.75 between the earlier and later means. The first late rating cannot exceed the preceding rating or the median of the preceding three. Earlier ratings must be at least 0.50 above the later mean to count as support. Later ratings must be at least 0.50 below the earlier mean. Require at least two supporting ratings on each side, half of the earlier group and two thirds of the later group. Score every qualifying split and keep the strongest.

### Where the rules overlap

Five installments qualify for Long Goodbye, nine for Late Fade and two for both. Akashic Records S1 and Angel Beats! S1 pass both because even 15% of the decline before the ending is enough for Long Goodbye, and Late Fade tolerates a one-point early slide. The Collapse wins both. Neither rule guarantees a quiet graph.

For a future distinction, compare how much of the drop occurs by the middle. Among descending quarter means, a higher early share is evidence for Long Goodbye. A small early share supports Late Fade. This could separate timing without penalizing a bumpy ending. The current run leaves both eligibility rules unchanged.

### Late Fade weights

Test the minimum unrounded, then round the difference in group means to hundredths with ties up. The raw bands use the old 6.75 fit maximum for comparison. The new default moves five points from the best positive band to fit, scaling positive rewards by 10.75 / 15.75. Negative amounts stay intact. The unspecified 1.78–1.99 range uses a straight line from −9.50 at 1.77 to −15 at 2.00. Angel Beats! is the only selected split in this interval.

| Drop | Raw band | Default points |
|---|---:|---:|
| 0.75–0.93 | 9.50 | 6.484 |
| 0.94–1.16 | 15.75 | 10.750 |
| 1.17–1.29 | 9.50 | 6.484 |
| 1.30–1.45 | 4 | 2.730 |
| 1.46–1.61 | −4 | −4 |
| 1.62–1.77 | −9.50 | −9.50 |
| 1.78–1.99 | −9.739 to −14.761 | Same |
| ≥2 | −15 | −15 |

Add 45 base, the decline amount, support, consistency and statistical fit. The maximum remains 90.

- **Support** uses the smaller fraction of supporting episodes on either side. Scale 50% to 100% linearly from 0 to 9.45 points.
- **Consistency** compares the opening and middle means. It earns 13.05 for equality and falls linearly to zero at a difference of 1.25. The optional extra penalty for an elevated middle has been removed. Shooting Star still runs independently.
- **Statistical fit** earns up to 11.75 for the proportion of the total squared variation explained by replacing one mean with a separate mean on each side.

### Tests and results

The [four runs](current/fade_trials.csv) each reselect the strongest split. The two consistency tests start from the reweighted formula and run independently.

- **Subtract** reduces decline points by 13.05 minus the consistency points earned. Consistency itself still counts. Every lost consistency point costs two points overall, up to the zero-consistency threshold. The adjusted decline can fall below −15.
- **Signed** extends the consistency line through zero at 1.25 to −13.05 at 2.50 and beyond. With the current eligibility rule only a middle above the opening can reach negative points. Only Haruhi S2 crosses 1.25 here. Its 1.625 gap costs 3.915 points. This test preserves the scores of the other eight matches.

| Installment | Previous branch | Raw bands | Reweighted | Subtract | Signed |
|---|---:|---:|---:|---:|---:|
| Akashic Records S1 | 64.54 | 46.54 | 49.22 | 39.65 | 49.22 |
| Angel Beats! S1 | 66.30 | 49.25 | 52.39 | 46.05 | 52.39 |
| BlueLock S1 | 69.99 | 65.50 | 63.57 | 57.26 | 63.57 |
| Dandadan S1 | 61.15 | 43.90 | 46.17 | 36.60 | 46.17 |
| Haruhi S1 | 69.99 | 53.24 | 54.51 | 52.77 | 54.51 |
| Haruhi S2 | 62.51 | 62.51 | 58.17 | 45.12 | 54.26 |
| Log Horizon S1 | 65.53 | 54.28 | 55.14 | 51.06 | 55.14 |
| Nabari no Ou S1 | 77.77 | 70.52 | 71.04 | 70.01 | 71.04 |
| Sakamoto S1 | 69.02 | 51.77 | 54.78 | 49.99 | 54.78 |

The four runs agree on every split and winner. Relative to the [previous branch](https://github.com/gitgudoizys/finerprinty/commit/abd3c0f4739f9fc86675649c88e60315b6f8f52d), only BlueLock S1 changes archetype.

### Three worked examples

| Installment | Split | Earlier → later | Decline | Support | Consistency | Fit | With 45 base |
|---|---|---|---:|---:|---:|---:|---:|
| Nabari no Ou S1 | After E18 | 6.819 → 5.500 | 2.730 | 7.088 | 12.025 | 4.197 | 71.04 |
| BlueLock S1 | After E17 | 8.250 → 7.036 | 6.484 | 2.779 | 6.743 | 2.565 | 63.57 |
| Sakamoto S1 | After E08 | 7.375 → 4.875 | −15 | 9.450 | 8.265 | 7.062 | 54.78 |

**Nabari** has quarter means of 6.714, 6.813 and 5.429. The middle rises slightly, keeping nearly all the consistency reward. The opening-to-ending drop of 1.286 also falls short of Long Goodbye. For Late Fade, support is 16/18 and 7/8. The weaker share of 87.5% earns 7.0875 points. The drop rounds to 1.32. E18 beats E19 at 70.55 and E20 at 70.02. It keeps Late Fade.

**BlueLock** has quarter means of 8.583, 7.979 and 7.042. The middle trails the opening by 0.604 and the ending trails the middle by 0.938. Both pass the Late Fade gates. A correlation of −0.313 misses Long Goodbye, and E17 also triggers the plateau veto. The old E19 split has better support but a 1.384 drop. It earns 62.60. The 1.214 drop after E17 gains 3.754 decline points and wins the internal comparison despite weaker support of 11/17 and 5/7. The Collapse scores 63.60 and Heart Monitor wins at 69.89.

**Sakamoto** has a high whole-season SD of 1.520. Part of that spread is precisely the difference between the two sections. The population SDs within them are 0.952 and 0.976. The fit formula uses the whole-season SD in its denominator.

- Total squared variation is 12 × 1.5201² ≈ 27.7292 using unrounded SD.
- The difference between the means explains (8 × 4 / 12) × 2.50² = 16.6667.
- The remaining 11.0625 comes from variation within the sections. Fit is 16.6667 / 27.7292 = 60.11%, worth 7.062 points.
- All eight earlier and four later ratings pass support. The 2.50 decline costs 15. The Collapse wins at 80.49.

Nine 8s followed by three 7s have zero spread within each side and earn all 11.75 fit points. A constant show has no decline. Increasing the within-side spread while keeping group sizes and means fixed reduces fit.

## The Collapse

The split leaves at least two episodes on each side. More than a third of the installment must precede it. The earlier mean must exceed the later mean by at least 1.25. The first low episode must fall at least 1.25 from its immediate predecessor and 0.50 from the median of the preceding three. Reject any split with an earlier consecutive pair both at or below the later mean. Also reject a second post-break rating higher than the earlier mean minus 0.50. This immediate rebound check remains separate from support.

| Component | Calculation | Maximum |
|---|---|---:|
| Base | Qualifying split | 50 |
| Sustained decline | Earlier minus later mean, 1.25 to 3.00 | 15 |
| Initial crash | 7.5 from immediate fall over 1.25–3.50 plus 4.5 from median fall over 0.50–3.00 | 12 |
| Ending support | Average graded support of the ending | 11.25 |
| Abruptness relative to normal movement | Smaller initial fall minus prior mean absolute movement, 0.50–1.50 | 6.75 |
| Opening and ending similarity | Subtract a symmetric penalty based on the first and last quarter means | −15 to 0 |

The positive weights interpolate linearly with clamped endpoints. The support and opening penalties have explicit steps. The strength ceiling is 95. In [the split table](current/declines.csv), the immediate and median points are subparts of combined crash points. Count the combined column once.

### Graded ending support

The old binary support gates on both sides have been removed for this shape. Only the ending contributes support. The cutoff is the earlier mean minus 0.50. Subtract this cutoff from the episode rating. Each ending episode gets 11.25 divided by the length of the ending, multiplied by the following fraction.

| Relative to cutoff | ≤−4 | −2 | 0 | Just below +0.50 | +0.50 | +1 | +1.50 | ≥+2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Credit | 100% | 75% | 50% | ≈37.5% | −25% | −45% | −65% | −85% |

The positive line stays unchanged below +0.50. There is a step at +0.50, then a straight line through the negative anchors. At a cutoff of 6.23, a 6.24 earns 49.75%, a 6.73 gives −25% and an 8.23 gives −85%. No separate ending variance penalty applies.

The opening and ending comparison uses the same fixed first and last quarters as Late Fade. Take the absolute difference. The deduction stays at 15 through 0.50, then follows the old line through 12 at 0.75, 9.75 at 1.00 and 5.85 at 1.40. It drops from just over 4.875 to zero at exactly 1.50 and stays zero. This discourages a strong middle followed by a return to the original level.

### Abruptness relative to normal movement

An 8-to-6 fall is a two-point immediate drop. If the prior three-episode median is also 8, both initial measures give 2. In a series that normally moves 0.25 per episode the margin is 1.75, earning 6.75. In a series that normally moves 1.75 it is 0.25, earning zero. The initial crash credit is the same in both examples. Abruptness reuses the crash measurements and adds the prior movement comparison. The two components together can give 18.75 of 45 points above base.

### Worked examples

- Nabari after E20 has a 1.4042 gap and two 1.50 initial drops. Its normal earlier movement of 1.2105 leaves an abruptness margin of 0.2895, earning zero. The opening and ending differ by 1.2857, costing 6.964. E25 sits 0.5125 above the cutoff and now contributes −0.478. The total is 50 + 1.321 + 2.633 + 5.601 + 0 − 6.964 = **52.59**. Late Fade starts two episodes earlier and wins at 71.04.
- Haruhi S2 loses all 15 because 5.50 and 5.1875 differ by just 0.3125. Its Collapse drops from 71.84 to **57.85**.
- Dandadan has two initial drops of 5.75, so both initial components saturate. It earns 50 + 11.667 + 12 + 8.594 + 6.75 = **89.01**. Heart Monitor wins by 0.77. No opening similarity penalty applies.
- Naruto S1 still fails after E29 and E30 because E01–02 already form a sufficiently low pair. The second split also fails the rebound test.

| Changed Collapse score | Previous | Current | Why |
|---|---:|---:|---|
| Angel Beats! S1 | 81.68 | 82.50 | Opening fee removed |
| BlueLock S1 | 59.13 | 63.60 | Opening fee removed |
| Haruhi S1 | 75.91 | 78.34 | Opening fee removed |
| Log Horizon S1 | 77.70 | 79.52 | Opening fee removed, E25 loses 1.84 support points |
| Nabari no Ou S1 | 53.77 | 52.59 | E25 loses 1.18 support points |
| Sakamoto S1 | 79.68 | 80.49 | Opening fee removed |

No winning label changes from the Collapse adjustments alone.

## Peak experiments

### Candidate selection

The original historical classifier evaluated complete runs above the floor and prioritized total surplus. It could never choose E01–02 from a qualifying E01–03 run. The current search scores **every eligible contiguous subrange**. Episodes omitted when trimming become ordinary outside episodes again, including when evaluating the valleys. Trimmed regions can qualify even when their full run failed. The previous tuning pass expanded detection from 18 to 31 installments.

- The floor is the lower of 7.50 and the season median. Every score in a peak must be strictly above it. Minimum length is 9% rounded to nearest with ties up and a minimum of one. A qualifying mean is at least the season mean plus 1.00. Total surplus over the floor must reach 1.50.
- Choose at most one window per above-floor run. Any pair of consecutive selected windows must have a valley averaging at least 1.00 below the weaker peak mean. A single peak must be internal and beat the stronger opening or ending quarter mean by at least 0.60. A pair cannot cover both endpoints simultaneously.
- For three or more peaks, rank the selected windows by surplus. Each extra window must be within 0.50 of the weaker of the top two means or higher and have at least half that weaker window's surplus.
- Score individual windows and compatible sets, including competing peak counts. Select the strongest final score, then greater coverage, then fewer peaks, then the first in chronological search order. The E runs skip the coverage tiebreaker. All 22 runs consider the same 216 options. Only one peak pattern enters the ranking per installment. Nothing imposes a minimum final score on qualifying patterns.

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

### Base schedules

Each selected peak independently compares its minimum to each outside episode. Episodes in any selected peak are excluded. Use the gap between the peak minimum and the rival rating. Maximize the distance-adjusted cost per peak, then average those costs. All schedules use the same distance scale.

| Gap | >1 | 1 | 0.75 | 0.50 | 0.25 | 0 | −0.50 | Below −0.50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Beta Version and D | 0 | 3 | 6 | 9 | 12 | 15 | 15 | 15 |
| C and C1-old to C3-old | 0 | 0 | 4 | 8 | 12 | 16 | 19 | 20 |
| C1, C2, C3 | 0 | 2 | 4 | 8 | 12 | 16 | 19 | 20 |

Beta uses the former A schedule. C keeps distinguishing a tie from an outsider that beats the weakest included episode. It also charges less when the peak is clearly stronger. For In/Spectre S1 with E06–07 held fixed, the E01–03 option leads E01–02 by 3.027 points before fees. Beta's costs of 9 versus 6 leave a 0.027 advantage. C's 8 versus 4 reverse the order, giving E01–02 a 0.973 advantage. C changes the selected regions for In/Spectre, Angel Beats! and Hajime no Ippo relative to Beta.

| Distance to nearest peak edge | ≤25% | 40% | 45% | 50% | 65% | 80% | 100% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Penalty retained | 100% | 80% | 65% | 60% | 45% | 30% | 20% |
| D through D3 relief applied | 0% | 30% | 37.5% | 45% | 60% | 80% | 100% |

Distance is the difference in episode indices divided by installment length. Interpolate between anchors. D considers a window of 24% of installment length centered on each rival, rounded to nearest, with any extra episode on the right and the window shifted inward at the ends. Exclude selected peaks from the mean. The peak minimum minus that mean unlocks 5 points of relief at 1.25, 10 at 1.75 and 15 at 2.30. Apply the distance fraction, stop at zero penalty, then choose the highest remaining cost. A distant episode can no longer soften a nearby rival's penalty.

### Three variations on each schedule

- **A1, C1, D1** multiply the original cost by 3 for an adjacent outsider, by 2 for other distances strictly below 25%, and otherwise use regular retention. Exactly 25% receives ordinary retention. Multiplication follows C's initial cap. A zero cost stays zero.
- **A2, C2, D2** extend the window through each nearby rival, including every intervening rating. At the same near distances use 50% retention when SD does not increase, rising linearly to 100% at an increase of 1.50. Distant rivals retain ordinary distance scaling. For a peak of two 10s, including 9.25 across two 6s gives SD 1.857 and retains 100%. Across two 8s it gives SD 0.90 and retains 80%. This tests the proposed direction literally. It makes a compatible outsider cheaper to leave out.
- **A3, C3, D3** keep ordinary distance scaling and assess the boundary separately. If the immediate neighbor remains above the run floor and including it still clears the mean cutoff, charge 15 for excluding it when SD rises by at most 0.50. Taper to zero by a rise of 0.75. Count only the stronger of the two edges per peak. This cost adds to the highest ordinary rival cost and cannot be relieved by distant context. This test can also penalize a boundary even if extending it would worsen the valley or another component. It is experimental.

### Revised C and relief tests

**C1, C2 and C3** now charge two points when the peak minimum is exactly 1.00 above a rival, before proximity scaling. Interpolate from four points at 0.75. A gap over 1.00 costs zero. Compare each with its own previous schedule, labeled C1-old, C2-old and C3-old. Plain C stays unchanged.

- C1 lowers the selected peaks by 3 points for Naruto S1, Hajime no Ippo S1 and In/Spectre S1, and by 0.30 for Goblin Slayer S1. Naruto's E15 at 9 is exactly one below E16–19. The adjacency multiplier makes the fee 6. Averaging over two peaks costs 3.
- C2 and C3 each lower Naruto by 1 and Goblin Slayer S1 by 0.30. None of the three changes the selected regions or an overall winner against its own control.

**D4** keeps D3's separate border charge and changes only the percentage of context relief applied. This percentage multiplies the eligible 5, 10 or 15 points of relief. The remaining rival cost cannot go below zero. Use straight lines between the anchors starting at 10%. D4g additionally requires a difference of at least two in episode numbers.

| Distance | Below 10% | 10% | 25% | 40% | 50% | 65% | 80% | 100% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D3 | 0% | 0% | 0% | 30% | 45% | 60% | 80% | 100% |
| D4 | 0% | 20% | 30% | 45% | 60% | 75% | 90% | 100% |

D4 raises eight selected scores. Dandadan S1 gains 3.67, Haruhi Movie 1 gains 1.86, Goblin Slayer S2 gains 1.67, Sakamoto S1 gains 1.50, Log Horizon S1 gains 1.35, Vinland Saga S2 gains 1.08, Naruto S1 gains 0.21 and Goblin Slayer S1 gains 0.17. No regions or winners change. D4g affects just one losing candidate, Haruhi Movie 1 E02–03, from 28.25 to 27.10.

D3 is the more conservative choice. Dandadan E07 and E09 are both 10. The E09 neighborhood averages 7.417, qualifying for 15 points of relief. D4 applies 24.44% at distance 2/12, forgiving 3.67 points on a nearby tie. D4g still allows this. For Naruto's full pair, E08 used to cost 3.429 against E27–29. D4 softens E08 enough that E25 becomes the strongest remaining rival at 3.00. Averaging the difference over two peaks explains the small gain.

### Replacing Coverage

Every E run removes the positive Coverage component, the 10-point fee for covering over half the installment, and the preference for greater coverage on ties. The available budget is zero for a single peak, five for two and nine for three or more. The ordinary border charge still applies.

| Test | Starting rules | How the freed budget is spent |
|---|---|---|
| E0 | D3 | Leave it unused |
| E1 | D3 | Multiply the budget by the average of 1 − border charge / 15 across peaks |
| E2 | D3 | Reward clear drops. Each actual outward step earns 0% at zero and 100% at 2.50 or more. Average within each peak, then across peaks. |
| E3 | D4 | Apply the E1 border reward with earlier relief |
| E4 | D3 | Apply E1 and count a one-episode peak as zero in the average. A singleton remains eligible. |

E1, E2 and E3 all give two isolated highs enough credit to flip Takt op.Destiny S1 from Final Boss to Double Peak and Metallic Rouge S1 from Singular to Double Peak relative to Beta. E4 avoids those two flips. Its tradeoff is that genuine isolated highs also lose the reward. Erased S1 drops from 85.83 to 83.83 but still wins with three peaks.

**E4 is the strongest candidate for a follow-up.** Compared with D3, it changes only one selected peak region, Log Horizon S2. It also lets Naruto's longer pair beat Heart Monitor. Against Beta, the same nine installments have a winning peak and every primary label agrees. Six peak selections differ, including matches below first place.

| Installment | Beta Version | E4 |
|---|---|---|
| Hajime no Ippo S1 | E01–02 + E10 · 66.04 | E01–03 + E10 · 65.49 |
| Haruhi S2 | E09 · 75.47 | E06–10 · 62.61 |
| Log Horizon S2 | E02–03 + E22–23 · 71.90 | E01–03 + E22–23 · 72.25 |
| Naruto S1 | E16–19 + E27–29 · 78.60 | E12–19 + E27–29 · 75.40 |
| Naruto S2 | E40–43 + E45–48 · 63.08 | E38–43 + E45–48 · 60.60 |
| Vinland Saga S2 | E09–10 + E22–23 · 78.96 | E08–10 + E21–23 · 78.84 |

### Measured results

Mean strengths cover the same 31 eligible peak matches. All runs search 216 complete combinations. Changed regions include changes of peak count relative to Beta.

| Setting | Mean peak strength | Changed regions | Peak winners | Naruto E12–19 | Naruto E16–19 | Vinland both full | Vinland both trimmed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Beta Version | 63.74 | 0 | 9 | 70.62 | 78.60 | 73.97 | 78.96 |
| A1 | 56.01 | 7 | 9 | 63.12 | 75.60 | 63.72 | 70.34 |
| A2 | 64.90 | 3 | 9 | 71.60 | 78.60 | 74.96 | 78.96 |
| A3 | 60.99 | 5 | 8 | 70.62 | 71.10 | 73.97 | 63.96 |
| C | 63.41 | 3 | 9 | 67.84 | 79.67 | 69.80 | 78.84 |
| C1-old | 56.64 | 8 | 9 | 57.84 | 79.67 | 59.72 | 70.84 |
| C2-old | 64.56 | 3 | 9 | 69.98 | 79.67 | 71.13 | 78.84 |
| C3-old | 60.33 | 5 | 8 | 67.84 | 72.17 | 69.80 | 63.84 |
| C1 | 56.34 | 8 | 9 | 57.84 | 76.67 | 59.72 | 70.84 |
| C2 | 64.52 | 3 | 9 | 69.98 | 78.67 | 71.13 | 78.84 |
| C3 | 60.29 | 5 | 8 | 67.84 | 71.17 | 69.80 | 63.84 |
| D | 63.99 | 0 | 9 | 73.08 | 78.60 | 75.72 | 80.84 |
| D1 | 56.08 | 7 | 9 | 64.29 | 75.60 | 63.72 | 70.34 |
| D2 | 65.20 | 3 | 9 | 74.06 | 78.60 | 76.84 | 81.40 |
| D3 | 61.22 | 6 | 8 | 73.08 | 71.10 | 75.72 | 65.84 |
| D4 | 61.59 | 6 | 8 | 73.29 | 71.10 | 76.80 | 65.84 |
| D4g | 61.59 | 6 | 8 | 73.29 | 71.10 | 76.80 | 65.84 |
| E0 | 60.12 | 7 | 8 | 70.40 | 69.85 | 73.84 | 65.00 |
| E1 | 62.84 | 8 | 10 | 75.40 | 72.35 | 78.84 | 65.00 |
| E2 | 62.14 | 8 | 10 | 75.40 | 74.10 | 78.84 | 68.63 |
| E3 | 63.21 | 8 | 10 | 75.62 | 72.35 | 79.92 | 65.00 |
| E4 | 61.84 | 6 | 9 | 75.40 | 72.35 | 78.84 | 65.00 |

**Naruto S1** holds E27–29 fixed. D3 charges 15 for leaving out E15, which is above the floor and raises SD by only 0.40 when included. Averaged across the two peaks this costs 7.50. The full candidate also gets relief on distant E08 against E27–29. It wins the peak comparison 73.08 to 71.10. Heart Monitor wins overall at 74.51.

The full pair covers 11/35 and earns 2.679 Coverage points. The short pair covers 7/35 and earns 1.25. Removing those rewards leaves 70.40 and 69.85. E4 gives the full pair 5 because both borders are complete. Trimming the first peak earns only 2.50 across the pair. The final comparison is **75.40 against 72.35**. The longer pair beats Heart Monitor by 0.89.

**Vinland Saga S2** compares E08–10 + E21–23 against E09–10 + E22–23. The two omitted neighbors raise the SD by 0.354 and 0.374. Each earns the full boundary charge under the third variants. A1, C1 and D1 choose a different candidate entirely, Singular Peak E22–23. All third variants choose both full regions. Heart Monitor at 88.09 wins every run.

**Healing Magic S1** keeps E01–02 + E07–09 in all runs, scoring 86.19 in Beta and 87.63 in E4. Taking in E03 at 6.50 raises SD from 0.25 to 1.080, above the boundary taper, so the shorter peak is still defensible.

**Log Horizon S2** changes from Double Peak to Singular Peak E22–23 in A1, A3, C1, C3, D1 and D3. D3's extra boundary cost also lowers some weak candidates, including BlueLock S2 and Sakamoto by 15. No eligibility threshold has been added.

[Ten random series and Naruto](current/peak_map.md) · [Selected regions and winners](current/peak_exclusivity.csv) · [All candidate scores](current/peak_candidates.csv) · [Rival and boundary details](current/peak_variance.csv)
