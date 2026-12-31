# How the scores add up

These examples use the embedded ratings. The calculator uses full precision internally. Tables round for readability. A strength describes the fit to one pattern. It is not a probability.

## Landmine

Removing a few episodes should leave a quieter show if those episodes explain its volatility. The revised score tests both how much movement disappears per share removed and how much remains.

### Which episodes count?

Each dip must be internal, with a recovery after it. A consecutive dip may last up to 10% of the installment rounded down, with a minimum allowance of one episode. There can be multiple dips. Every episode in a dip must be at least **1.50** below the lowest remaining score. The detector tests all qualifying cuts between sorted scores and keeps the highest total, breaking ties in favor of more dip episodes.

The score starts at **50**. Depth adds 10 points per point of **mean** separation beyond 1.50, capped at 25. The 1.50 is the minimum separation already required to qualify. A single episode exactly at that minimum adds zero. A mean separation of 4.00 earns all 25.

Naruto's E02, E11, E20 and E31 score 3.50, 4.25, 3.00 and 4.00. The remaining minimum is 6.00. Even the highest dip clears the cutoff by 0.25. The mean dip is 3.6875, so the depth contribution is 10 × (6.00 − 3.6875 − 1.50) = **8.125**.

### How much of the movement did the dips explain?

Movement is the mean absolute difference between consecutive episodes. Remove all dips at once and reconnect the remaining episodes in order. With movements A before and B after, and fraction p removed, compute the following.

1. Relative decrease R = (A − B) / A. Use zero for zero starting movement.
2. Divide R by p. For example, cutting 5% to remove 10% of movement and cutting 10% to remove 20% both yield 2.
3. Start with 25 × clamp((R / p) / 3, 0, 1) points. The chosen full-credit benchmark is a decrease three times the share removed. Zero or negative decreases earn nothing.
4. Multiply by clamp((1.14 − B) / 0.41, 0, 1). Keep all the points through 0.73, taper to zero at 1.14 and keep zero above it. These reference values come from the existing steady-run and Heart Monitor checks. Movement alone cannot establish either archetype.

The earlier formula used 50 × (A − B), capped at 25 and floored at zero. So 1.70 → 1.40 earned 15 and 0.85 → 0.70 earned 7.5. Both drop 17.65%. At 10% removed, both now earn 14.706 points before checking the remainder. The first keeps zero and the second keeps all 14.706.

| Installment | Removed | Movement before → after | Drop | Drop / share | Before remaining check | Retained | Final volatility points |
|---|---:|---:|---:|---:|---:|---:|---:|
| Haruhi S1 | 1/14 | 1.8269 → 1.5625 | 14.47% | 2.026 | 16.886 | 0% | 0 |
| Haruhi Movie 1 | 1/7 | 1.4167 → 0.9000 | 36.47% | 2.553 | 21.275 | 58.54% | 12.453 |
| Log Horizon S1 | 2/25 | 1.0521 → 0.9659 | 8.19% | 1.024 | 8.532 | 42.46% | 3.623 |
| Naruto S1 | 4/35 | 1.6471 → 1.2333 | 25.12% | 2.198 | 18.316 | 0% | 0 |

| Installment | Episodes | Base | Depth | Volatility | New total | Previous |
|---|---|---:|---:|---:|---:|---:|
| Haruhi S1 | E12 | 50 | 0 | 0 | 50.00 | 63.22 |
| Haruhi Movie 1 | E05 | 50 | 0 | 12.453 | 62.45 | 75.00 |
| Log Horizon S1 | E22–23 | 50 | 2.50 | 3.623 | 56.12 | 56.81 |
| Naruto S1 | E02, E11, E20, E31 | 50 | 8.125 | 0 | 58.125 | 78.81 |

All four retain the secondary trait. The correction removes a direct incentive for cutting more episodes. It does not account for every difference in the spacing of dips or the small number of transitions in a short installment. See [all inputs and unrounded results](current/landmines.csv).

## Late Fade in Nabari no Ou

### Why the split after E18 qualifies

The opening and ending windows are the first and last quarters rounded to seven episodes each. The middle is everything between them.

| Window | Mean |
|---|---:|
| E01–07 | 6.7143 |
| E08–19 | 6.8125 |
| E20–26 | 5.4286 |

The middle can trail the opening by at most 1.00. Here it leads by 0.0982. The ending must trail the middle by at least 0.75. It trails by 1.3839. These windows check the overall shape. A separate search chooses the break.

A break needs at least two thirds of the installment before it and at least two episodes after it. The first late score must be no higher than either the last earlier score or the median of the previous three. The early mean must exceed the late mean by at least 1.25. At least two episodes on each side must support the break, including at least half the earlier episodes and two thirds of the later ones.

For E01–18 versus E19–26, the two means are 6.81944 and 5.50000. E19 scores 6.00 against E18 and the prior three-episode median, both 6.50.

- An earlier score supports the break at 5.50 + 0.50 = 6.00 or higher. E03 and E05 miss it. That leaves 16/18.
- A later score supports it at 6.81944 − 0.50 = 6.31944 or lower. Only E25 misses it. That leaves 7/8.
- Use the smaller fraction, 87.5%.

### Why the score stops at 66.45

| Component | Calculation | Earned | Available |
|---|---|---:|---:|
| Starting points | Qualifying split | 45 | 45 |
| Drop size | 15.75 × (1.31944 − 1.25) / (3 − 1.25) | 0.6250 | 15.75 |
| Support | 13.50 × (0.875 − 0.50) / 0.50 | 10.1250 | 13.50 |
| Opening and middle agreement | 9 × (1 − 0.098214 / 1.25) | 8.2929 | 9 |
| Fit | 6.75 × 0.357210 | 2.4112 | 6.75 |
| **Total** | | **66.4540** | **90** |

Fit measures the fraction of squared variation explained by replacing the season mean with the two group means. The split explains (18 × 8 / 26) × 1.31944² = 9.6421 out of 26.9928, or 35.72%. Early fluctuations remain even with separate means.

| Break after | Early mean | Late mean | Drop | Support | Fit | Strength |
|---|---:|---:|---:|---:|---:|---:|
| E18 | 6.8194 | 5.5000 | 1.3194 | 87.50% | 35.72% | **66.45** |
| E19 | 6.7763 | 5.4286 | 1.3477 | 85.71% | 34.42% | 66.14 |
| E20 | 6.7375 | 5.3333 | 1.4042 | 83.33% | 33.71% | 65.96 |

Later splits miss the 1.25 drop. From E18 to E20 the extra drop earns 0.7625 more, while the weaker support costs 1.125 and the weaker fit costs another 0.136. E18 wins narrowly. The sharpest score change need not be the best start of the fade.

The main constraint is the drop scale. It assigns zero drop points at the qualifying threshold and reserves full credit for a three-point decline. The modest drop and strong support describe a consistent but moderate fade. The formula is unchanged.

## Peak selection and scoring

The [selection rules](README.md#peaks) determine which regions can count. Runs are ranked by total surplus over the floor. They survive only if separated from the nearest accepted peaks by valleys averaging at least 1.00 below the weaker peak mean. A third or later peak joins the two strongest if it is within 0.50 of the weaker mean or higher and has at least half its surplus. Otherwise it stays outside the selected pair. For a pair, the opening and ending cannot both be covered. All selected peaks are excluded together when looking for an outside rival.

The tables below show **net** terms. In the raw JSON the historical positive exclusivity bonuses are added and then removed by the field named `exclusion`. The separate `deduction` field is the actual penalty. Subtract it only once.

For the calculations below, a range means linear scoring from zero to full points with values clamped to the range. Reversed ranges reward lower values.

### Singular Peak · Wistoria S1

E07 scores 8.75 against a 6.25 season mean. E01–02 average 7.125, below the 7.25 cutoff. The opening and ending means are 6.8333 and 5.8333.

| Term | Range and weight | Points |
|---|---|---:|
| Base | 45 | 45 |
| Height over season | 2.50 on 0.75 to 2.50, worth 15 | 15 |
| Lead over stronger end | 1.9167 on 0.60 to 2.50, worth 10 | 6.930 |
| Outside consistency | Population standard deviation 0.7027 on 1.75 down to 0.50, worth 10 | 8.378 |
| Additional height | 1.50 over the required height | 7.500 |
| Exclusivity and coverage | 8.75 inside versus 7.25 outside, 1/12 covered | 0 |
| **Total** | Ceiling 95 | **82.81** |

### Double Peak · Naruto S1

E12–19 average 9.21875, E27–29 average 9.41667 and the intervening E20–26 average 6.67857. The season mean is 7.35. The weaker peak mean controls both height terms.

| Term | Range and weight | Points |
|---|---|---:|
| Base | 50 | 50 |
| Valley depth | 2.54018 on 1 to 3, worth 12.5 | 9.626 |
| Peak similarity | Mean difference 0.19792 on 2 down to 0, worth 10 | 9.010 |
| Height over season | 1.86875 on 0.75 to 2, worth 7.5 | 6.713 |
| Coverage reward | 11/35 on 10% to 50%, worth 5 | 2.679 |
| Additional height | 0.86875 above the cutoff | 4.344 |
| Exclusivity | E14 at 7.75 inside versus E08 at 9.00 outside | −15 |
| Excess coverage | 11/35 is below half | 0 |
| **Total** | Ceiling 100 | **67.37** |

The pre-penalty score is 82.37135. The raw JSON also includes 15 old bonus points, making 97.37135. Canceling those 15 and deducting 15 for E08 yields 67.37135.

### Triple Peak · Erased S1

E03, E06 and E10 all score 9.00. Every other episode scores 6.23. These weights apply to three or more peaks.

| Term | Range and weight | Points |
|---|---|---:|
| Base | 50 | 50 |
| Number of peaks | 3 on 2 to 5, worth 9 | 3 |
| Median peak mean over season | 2.0775 on 0.75 to 2, worth 13.5 | 13.5 |
| Mean valley depth | 2.77 on 1 to 3, worth 13.5 | 11.9475 |
| Coverage reward | 3/12 on 15% to 60%, worth 9 | 2 |
| Additional height | 1.0775 above the cutoff | 5.3875 |
| Exclusivity and excess coverage | No deductions | 0 |
| **Total** | Ceiling 95 | **85.835** |

### Exclusivity and the alternative height calculation

Every peak type loses an extra 10 points if the selected regions cover **more than half** the installment. Separately, the current exclusivity penalty compares the **lowest individual score inside** the selected regions to the **highest individual score outside**. A single outside episode is enough. Ties and multiple rivals do not stack.

| Lowest inside minus highest outside | More than 1 | 1 | 0.75 | 0.50 | 0.25 | 0 or less |
|---|---:|---:|---:|---:|---:|---:|
| Penalty | 0 | 3 | 6 | 9 | 12 | 15 |

Of 18 current matches, 13 lose 15, three lose 12 and two lose zero. The penalty cannot distinguish a tie from an outside episode two points higher.

The optional experiment changes only the additional height term. Use `runset(compare_outside=True)` after initialization. Let P be the weakest **peak mean**, H the highest outside episode and A the [current height adjustment](README.md#peaks). The alternative is A/2 + 5 × clamp(P − H, −1, 1). A lead of 0.50 earns 2.50 on this second part, a tie earns zero and trailing by 0.50 costs 2.50. The original season-mean eligibility check and floor penalty stay fixed for comparison.

For Naruto, P − H = 9.21875 − 9 = 0.21875. The new term is 4.34375/2 + 1.09375 = 3.265625, giving **66.29**. E08 still triggers the full floor penalty. Because the same outside episode now affects two terms, this remains an experiment. It changes no winners across the 39 eligible installments. See [all 18 comparisons](current/peak_exclusivity.csv).
