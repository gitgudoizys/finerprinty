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
        self.assertEqual(noisy['volatility_points'], 0)
        self.assertAlmostEqual(quiet['volatility_points'], 25 * (0.15 / 0.85) / 0.30)
        # Doubling both the reduction and the share earns the same points.
        small = f.landmine_volatility(0.8, 0.72, 0.05)
        large = f.landmine_volatility(0.9, 0.72, 0.10)
        self.assertAlmostEqual(small['volatility_points'], large['volatility_points'])
        self.assertAlmostEqual(f.landmine_volatility(0.8, 0.72, 0.10)['volatility_points'],
                               small['volatility_points'] / 2)
        self.assertEqual(f.landmine_volatility(0.5, 0.6, 0.1)['volatility_points'], 0)
        self.assertEqual(f.landmine_volatility(0, 0, 0.1)['volatility_points'], 0)
        self.assertAlmostEqual(f.landmine_volatility(2, 0.935, 0.1)['quiet_factor'], 0.5)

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
        for lead, delta in [(-2, -5), (-0.5, -2.5), (0, 0), (0.5, 2.5), (2, 5)]:
            self.assertEqual(f.peak_height_points(1, lead, True), 2.5 + delta)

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
            'Next Senki Ehrgeiz S1': 'Simply average',
            'Wistoria: Wand and Sword S1': 'Singular Peak',
        })

    def test_collapse_competes_with_fade(self):
        nabari = self.current[self.index['Nabari no Ou S1']]
        self.assertEqual(nabari['The Collapse']['crash_bonus'], 0)
        self.assertEqual(f.grade(nabari['The Collapse']), '62.84')
        self.assertEqual(nabari['Late Fade']['b'], 18)
        fade = nabari['Late Fade']
        self.assertAlmostEqual(fade['gap_points'], 0.625)
        self.assertAlmostEqual(fade['support_points'], 10.125)
        self.assertAlmostEqual(fade['stability_points'], 8.292857142857)
        self.assertAlmostEqual(fade['fit_points'], 2.41116751269)
        self.assertAlmostEqual(fade['pts'], 45 + sum(v for k, v in fade.items() if k.endswith('_points')))
        for season in (1, 2, 3):
            self.assertNotIn('The Collapse', self.current[self.index[f'Naruto S{season}']])

    def test_landmine_is_secondary(self):
        expected = {'Haruhi Suzumiya S1': '50.00', 'Haruhi Suzumiya Movie 1': '62.45',
                    'Log Horizon S1': '56.12', 'Naruto S1': '58.12'}
        matches = {}
        for i in f.order:
            self.assertNotIn('The Landmine', self.current[i])
            mine = f.data[i]['landmine']
            self.assertEqual('The Landmine' in f.newtraits(i), mine is not None)
            if mine:
                matches[f.short(i)] = f.grade(mine)
                self.assertAlmostEqual(mine['pts'], 50 + mine['depth_points'] + mine['volatility_points'])
        self.assertEqual(matches, expected)
        i = self.index['Naruto S1']
        self.assertEqual(f.head(i, self.current[i]), 'Heart Monitor')
        mine = f.data[i]['landmine']
        self.assertEqual(mine['reg'], 'E02, E11, E20, E31')
        self.assertEqual(mine['min_gap'], 1.75)
        self.assertEqual(mine['depth_points'], 8.125)
        self.assertEqual(mine['volatility_points'], 0)
        self.assertAlmostEqual(mine['drop_per_share'], 2.1979166667)
        self.assertEqual(mine['movement_before'], f.data[i]['A'])
        self.assertAlmostEqual(mine['movement_after'], 37 / 30)
        self.assertEqual(self.current[i]['Double Peak']['reg'], 'E12–E19 + E27–E29')

    def test_peak_alternatives(self):
        i = self.index['Wistoria: Wand and Sword S1']
        self.assertEqual(f.runset(height=0.75)[i]['Double Peak']['reg'], 'E01–E02 + E07')
        self.assertEqual(self.current[i]['Singular Peak']['reg'], 'E07')
        self.assertEqual(self.current[i]['Singular Peak']['height_adjustment'], 7.5)
        vampire = self.current[self.index['The Vampire Dies S1']]['Singular Peak']
        self.assertEqual(vampire['height_adjustment'], -5)
        self.assertEqual(f.grade(vampire), '38.97')
        pair = self.current[self.index['Naruto S1']]['Double Peak']
        self.assertAlmostEqual(pair['height_adjustment'], 4.34375)
        self.assertFalse(f.wins(self.current, f.runset('1 ep')))

    def test_outside_height_comparison(self):
        option = f.runset(compare_outside=True)
        self.assertFalse(f.wins(self.current, option))
        for i in f.order:
            for name, q in self.current[i].items():
                other = option[i][name]
                if 'peaks' in q:
                    self.assertEqual(q['reg'], other['reg'])
                    self.assertEqual(q['deduction'], other['deduction'])
                else:
                    self.assertEqual(q, other)
        pair = option[self.index['Naruto S1']]['Double Peak']
        self.assertEqual(pair['weakest_mean'], 9.21875)
        self.assertEqual(pair['weak'], 7.75)
        self.assertEqual(pair['top'], 9)
        self.assertEqual(pair['deduction'], 15)
        self.assertEqual(f.grade(pair), '66.29')

    def test_heart_monitor_without_fee(self):
        for i, matches in self.old.items():
            if 'Heart Monitor' in matches:
                prior = matches['Heart Monitor']
                now = self.current[i]['Heart Monitor']
                self.assertNotIn('fee', now)
                self.assertAlmostEqual(now['pts'], prior['pts'] + prior['fee'])


if __name__ == '__main__':
    unittest.main()
