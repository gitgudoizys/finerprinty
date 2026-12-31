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
        # At fixed depth, a dip that accounts for more movement earns more.
        single, = f.land([7, 5, 7] + [7] * 17)
        shorter, = f.land([7, 5, 7] + [7] * 9)
        self.assertLess(single['pts'], shorter['pts'])
        # At the same (capped) movement credit, greater depth still earns more.
        shallow, = f.land([7, 5.5, 7, 7, 7, 7])
        deep, = f.land([7, 4, 7, 7, 7, 7])
        self.assertLess(shallow['pts'], deep['pts'])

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
            'Naruto S1': 'The Landmine',
            'Next Senki Ehrgeiz S1': 'Simply average',
            'The Vampire Dies S1': 'Simply average',
            'Wistoria: Wand and Sword S1': 'Singular Peak',
        })

    def test_collapse_and_repeated_landmines(self):
        nabari = self.current[self.index['Nabari no Ou S1']]
        self.assertNotIn('The Collapse', nabari)
        self.assertEqual(nabari['Late Fade']['b'], 18)
        for season in (1, 2, 3):
            self.assertNotIn('The Collapse', self.current[self.index[f'Naruto S{season}']])
        i = self.index['Naruto S1']
        mine = self.current[i]['The Landmine']
        self.assertEqual(mine['reg'], 'E02, E11, E20, E31')
        self.assertEqual(mine['min_gap'], 1.75)
        self.assertEqual(mine['movement_before'], f.data[i]['A'])
        self.assertAlmostEqual(mine['movement_after'], 37 / 30)
        self.assertEqual(self.current[i]['Double Peak']['reg'], 'E12–E19 + E27–E29')

    def test_peak_alternatives(self):
        i = self.index['Wistoria: Wand and Sword S1']
        self.assertEqual(f.runset(height=0.75)[i]['Double Peak']['reg'], 'E01–E02 + E07')
        self.assertEqual(self.current[i]['Singular Peak']['reg'], 'E07')
        self.assertFalse(f.wins(self.current, f.runset('1 ep')))

    def test_heart_monitor_without_fee(self):
        for i, matches in self.old.items():
            if 'Heart Monitor' in matches:
                prior = matches['Heart Monitor']
                now = self.current[i]['Heart Monitor']
                self.assertNotIn('fee', now)
                self.assertAlmostEqual(now['pts'], prior['pts'] + prior['fee'])


if __name__ == '__main__':
    unittest.main()
