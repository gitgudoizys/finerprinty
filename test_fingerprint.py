"""Regression tests for the current classifier and its Review 3 comparison."""
import unittest

import fingerprint as f


class ShapeTests(unittest.TestCase):
    def test_landmine_floor_and_recovery(self):
        mine, = f.land([7, 5.5, 7, 7, 5.5, 7])
        self.assertEqual(mine['reg'], 'E02, E05')
        self.assertEqual(mine['min_gap'], 1.5)
        self.assertFalse(f.land([7, 5.5, 7, 7, 5.51, 7]))
        self.assertFalse(f.land([5, 7, 7, 7, 7, 7]))
        self.assertFalse(f.land([7, 7, 7, 7, 7, 5]))
        self.assertFalse(f.land([7, 7, 5, 5, 7, 7]))
        pair, = f.land([7] * 9 + [5, 5] + [7] * 9)
        self.assertEqual(pair['reg'], 'E10–E11')

    def test_landmine_strength(self):
        # Removing the sole source of movement earns full credit at either length.
        single, = f.land([7, 5, 7] + [7] * 17)
        shorter, = f.land([7, 5, 7] + [7] * 9)
        self.assertEqual(single['pts'], shorter['pts'])
        self.assertEqual(shorter['volatility_points'], 25)
        # At the same (capped) movement credit, greater depth still earns more.
        shallow, = f.land([7, 5.5, 7, 7, 7, 7])
        deep, = f.land([7, 4, 7, 7, 7, 7])
        self.assertLess(shallow['pts'], deep['pts'])

    def test_landmine_normalization(self):
        # Same proportional drop and removed share, different residual volatility.
        noisy = f.landmine_volatility(1.70, 1.40, 0.10)
        quiet = f.landmine_volatility(0.85, 0.70, 0.10)
        self.assertAlmostEqual(noisy['drop_per_share'], quiet['drop_per_share'])
        self.assertAlmostEqual(noisy['volatility_points'], .2 * quiet['volatility_points'])
        self.assertAlmostEqual(quiet['volatility_points'], 25 * (0.15 / 0.85) / 0.30)
        # Doubling both the reduction and the share earns the same points.
        small = f.landmine_volatility(0.8, 0.72, 0.05)
        large = f.landmine_volatility(0.9, 0.72, 0.10)
        self.assertAlmostEqual(small['volatility_points'], large['volatility_points'])
        self.assertAlmostEqual(f.landmine_volatility(0.8, 0.72, 0.10)['volatility_points'],
                               small['volatility_points'] / 2)
        self.assertEqual(f.landmine_volatility(0.5, 0.6, 0.1)['volatility_points'], 0)
        self.assertEqual(f.landmine_volatility(0, 0, 0.1)['volatility_points'], 0)
        self.assertEqual(f.landmine_volatility(2, 0.935, 0.1)['quiet_factor'], .75)

    def test_retention_bands(self):
        for v, expected in [(.799, 1), (.8, .9), (.89, .9), (.9, .75), (.99, .75),
                            (1, .6), (1.09, .6), (1.1, .45), (1.19, .45),
                            (1.2, .35), (1.299, .35), (1.3, .2), (2, .2)]:
            self.assertEqual(f.landmine_retention(v), expected)

    def test_fade_bands(self):
        for low, high, value in [(.75, .93, 9.5), (.94, 1.16, 15.75), (1.17, 1.39, 11.25),
                                 (1.4, 1.66, 7.25), (1.67, 1.89, 5), (1.9, 2.4, 3), (2.41, 5, 2.25)]:
            self.assertEqual(f.fade_decline(low), value)
            self.assertEqual(f.fade_decline(high), value)
        self.assertEqual(f.fade_decline(.935), 15.75)
        self.assertEqual(f.fade_decline(1.3949), 11.25)

    def test_flat_groups_earn_full_fit(self):
        x = [8] * 9 + [7] * 3
        q = f.calc(x)['splits'][7]
        perfect = f.late_fade(q, 8, 8)
        self.assertAlmostEqual(perfect['pts'], 90)
        self.assertAlmostEqual(perfect['fit_points'], 6.75)
        x[-1] = 7.25
        self.assertLess(f.calc(x)['splits'][7]['fit'], 1)
        self.assertEqual(f.calc([8] * 12)['splits'][7]['fit'], 0)

    def test_shooting_star_edges(self):
        # Only E03–E04 can clear both edges.
        x = [5, 7, 7.5, 7.5, 7, 5]
        self.assertEqual(f.star(x)['reg'], 'E03–E04')
        for j in (1, 4):
            y = x.copy()
            y[j] += 0.01
            self.assertIsNone(f.star(y))

    def test_peak_length(self):
        for n, expected in [(12, 1), (25, 2), (35, 3), (50, 5)]:
            self.assertEqual(f.peak_minimum(n, '9%'), expected)
        self.assertEqual(f.peak_minimum(35, '9% ceil'), 4)
        self.assertEqual(f.peak_minimum(35, '1 ep'), 1)

    def test_peak_margin(self):
        for excess, adjustment in [(0, -5), (0.25, 1.25), (0.5, 2.5), (1, 5), (2, 10), (3, 10)]:
            self.assertEqual(f.peak_adjustment(excess), adjustment)

    def test_rival_distance(self):
        for d, factor in [(0, 1), (.25, 1), (.4, .8), (.45, .65), (.5, .6),
                          (.51, .59), (.65, .45), (.8, .3), (1, .2)]:
            self.assertAlmostEqual(f.interpolate(d, f.DISTANCE), factor)
        # E02 is a weaker but much closer rival than E10.
        x = [9, 8.5] + [5] * 7 + [10]
        p = (0, 1)
        r = f.peak_rival(x, p, range(1, 10), 'A', f.ranked_rivals(x, p, 'A'))
        self.assertEqual((r['rival'], r['cost'], r['distance']), ('E02', 9, .10))

    def test_alternative_fee_and_relief(self):
        for gap, value in [(1, 0), (.75, 4), (.5, 8), (.25, 12), (0, 16), (-.5, 19), (-.51, 20)]:
            self.assertEqual(f.alternative_penalty(gap), value)
        x = [9, 1, 1] + [3] * 8 + [9]
        p = (11, 12)
        r = f.peak_rival(x, p, range(11), 'D', f.ranked_rivals(x, p, 'D'))
        self.assertEqual(r['window'], 'E01–E03')
        self.assertEqual(r['relief'], 15)
        self.assertEqual(r['cost'], 0)

    def test_variance(self):
        self.assertEqual(f.peak_uniformity([10]), 0)
        self.assertEqual(f.peak_uniformity([9, 9]), 5)
        self.assertEqual(f.peak_uniformity([7.5, 9]), 0)
        self.assertAlmostEqual(f.peak_uniformity([9, 10]), 25/7)

    def test_collapse_bonus_replaces_old_credit(self):
        for margin, bonus in [(0.25, 0), (0.5, 0), (1, 3.375), (1.5, 6.75), (3, 6.75)]:
            q = dict(pts=66.75, cs=[0, 0, 0, 0, 1])
            f.score_collapse(q, dict(j=margin + 1, d=5, A0=1))
            self.assertEqual(q['crash_bonus'], bonus)
            self.assertEqual(q['pts'], 60 + bonus)


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f.initialize(f.SNAPSHOT)
        cls.old = f.review3()
        cls.current = f.runset()
        cls.index = {f.short(i): i for i in f.order}

    def test_winner_changes(self):
        changes = {f.short(i): f.head(i, self.current[i])
                   for i in f.wins(self.current, self.old)}
        self.assertEqual(changes, {
            'Erased S1': 'Triple Peak',
            'Log Horizon S2': 'Double Peak',
            'Nabari no Ou S1': 'Late Fade',
            'BlueLock S1': 'Late Fade',
            'Healing Magic S1': 'Double Peak',
            'Meiji Gekken S1': 'Singular Peak',
            'Metallic Rouge S1': 'Double Peak',
            'Naruto S1': 'Double Peak',
            'Takt op.Destiny S1': 'Double Peak',
            'Wistoria: Wand and Sword S1': 'Singular Peak',
        })

    def test_collapse_competes_with_fade(self):
        nabari = self.current[self.index['Nabari no Ou S1']]
        self.assertEqual(nabari['The Collapse']['crash_bonus'], 0)
        self.assertEqual(f.grade(nabari['The Collapse']), '62.84')
        self.assertEqual(nabari['Late Fade']['b'], 18)
        fade = nabari['Late Fade']
        self.assertAlmostEqual(fade['gap_points'], 11.25)
        self.assertAlmostEqual(fade['support_points'], 7.0875)
        self.assertAlmostEqual(fade['stability_points'], 12.024642857143)
        self.assertAlmostEqual(fade['fit_points'], 2.41116751269)
        self.assertAlmostEqual(fade['pts'], 45 + sum(v for k, v in fade.items() if k.endswith('_points')))
        for season in (1, 2, 3):
            self.assertNotIn('The Collapse', self.current[self.index[f'Naruto S{season}']])

    def test_landmine_is_secondary(self):
        expected = {'Haruhi Suzumiya S1': '48.38', 'Haruhi Suzumiya Movie 1': '60.96',
                    'Log Horizon S1': '53.90', 'Naruto S1': '59.54'}
        matches = {}
        for i in f.order:
            self.assertNotIn('The Landmine', self.current[i])
            mine = f.data[i]['landmine']
            self.assertEqual('The Landmine' in f.newtraits(i), mine is not None)
            if mine:
                matches[f.short(i)] = f.grade(mine)
                self.assertAlmostEqual(mine['pts'], 45 + mine['depth_points'] + mine['volatility_points'])
        self.assertEqual(matches, expected)
        i = self.index['Naruto S1']
        self.assertEqual(f.head(i, self.current[i]), 'Double Peak')
        mine = f.data[i]['landmine']
        self.assertEqual(mine['reg'], 'E02, E11, E20, E31')
        self.assertEqual(mine['min_gap'], 1.75)
        self.assertEqual(mine['depth_points'], 8.125)
        self.assertAlmostEqual(mine['volatility_points'], 6.41059027778)
        self.assertAlmostEqual(mine['drop_per_share'], 2.1979166667)
        self.assertEqual(mine['movement_before'], f.data[i]['A'])
        self.assertAlmostEqual(mine['movement_after'], 37 / 30)

    def test_movement_and_spread(self):
        s = f.data[self.index['Log Horizon S1']]
        self.assertAlmostEqual(s['A'], 25.25 / 24)
        self.assertAlmostEqual(s['S'], 1.177879450538127)
        self.assertAlmostEqual(s['landmine']['movement_after'], 21.25 / 22)

    def test_peak_alternatives(self):
        i = self.index['Wistoria: Wand and Sword S1']
        options = {}
        f.runset(height=.75, candidates=options)
        self.assertIn('E01–E02 + E07', [q['reg'] for q in options[i]])
        self.assertEqual(self.current[i]['Singular Peak']['reg'], 'E07')
        self.assertEqual(self.current[i]['Singular Peak']['height_adjustment'], 7.5)
        vampire = self.current[self.index['The Vampire Dies S1']]['Singular Peak']
        self.assertEqual(vampire['height_adjustment'], -5)
        self.assertEqual(f.grade(vampire), '47.72')

    def test_four_experiments(self):
        i = self.index['Naruto S1']
        h = self.index['Healing Magic S1']
        for e, score in zip('ABCD', ['78.64','75.27','79.70','79.14']):
            options = {}
            table = f.runset(experiment=e, candidates=options)
            self.assertFalse(f.wins(self.current, table))
            self.assertEqual(sum(map(len, options.values())), 216)
            self.assertEqual(f.grade(table[i]['Double Peak']), score)
            self.assertEqual(table[i]['Double Peak']['reg'], 'E16–E19 + E27–E29')
            self.assertEqual(table[h]['Double Peak']['reg'], 'E01–E02 + E07–E09')
            for j, choices in options.items():
                if not choices:
                    continue
                best = f.selected_peak(table[j])
                self.assertEqual(best['pts'], max(q['pts'] for q in choices))
                self.assertAlmostEqual(best['deduction'], f.mean([r['cost'] for r in best['rivals']]))
                self.assertAlmostEqual(best['raw'], best['base'] + sum(best['parts'].values()))
                for r in best['rivals']:
                    self.assertFalse(any(p[0] < int(r['rival'][1:]) <= p[1] for p in best['peaks']))
            if e == 'B':
                self.assertEqual(table[h]['Double Peak']['parts']['exclusivity'], 7.5)
                self.assertEqual(table[i]['Double Peak']['deduction'], self.current[i]['Double Peak']['deduction'])

    def test_old_and_trimmed_windows(self):
        i = self.index['Naruto S1']
        self.assertEqual(f.runset(experiment='prior')[i]['Double Peak']['reg'], 'E12–E19 + E27–E29')
        self.assertEqual(f.head(i, f.runset(uniformity=0)[i]), 'Heart Monitor')
        options = {}
        f.runset(candidates=options)
        self.assertEqual(len(options[i]), 38)
        old = next(q for q in options[i] if q['reg'] == 'E12–E19 + E27–E29')
        self.assertEqual(f.grade(old), '72.88')
        q = self.current[i]['Double Peak']
        self.assertAlmostEqual(q['deduction'], (3 + 15 * (1 - (12/35 - .25) * .2/.15))/2)
        self.assertEqual([r['rival'] for r in q['rivals']], ['E15', 'E15'])

    def test_heart_monitor_without_fee(self):
        for i, matches in self.old.items():
            if 'Heart Monitor' in matches:
                prior = matches['Heart Monitor']
                now = self.current[i]['Heart Monitor']
                self.assertNotIn('fee', now)
                self.assertAlmostEqual(now['pts'], prior['pts'] + prior['fee'])


if __name__ == '__main__':
    unittest.main()
