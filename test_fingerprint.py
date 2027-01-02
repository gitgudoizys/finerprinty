"""Regression tests for the current classifier and its Review 3 comparison."""
import unittest

import fingerprint as f


class ShapeTests(unittest.TestCase):
    def test_landmine_order(self):
        x = [7, 5.5, 7, 7, 5.5, 7, 7, 7, 7, 7]
        mine, = f.land(x)
        self.assertEqual(mine['reg'], 'E02, E05')
        self.assertEqual(mine['min_gap'], 1.5)
        self.assertFalse(f.land([7, 5.51] + [7]*8))
        self.assertFalse(f.land(x[:-1]))
        for y in [sorted(x), sorted(x, reverse=True), x[4:] + x[:4], x[2:] + x[:2]]:
            self.assertFalse(f.land(y))
        other, = f.land(x[2:7] + x[:2] + x[7:])
        self.assertEqual(mine['pts'], other['pts'])
        self.assertEqual(mine['connected_penalty'], 0)
        # A later, deeper dip can still qualify if the outer episode is ordinary for that partition.
        only, = f.land([5, 7, 3, 7, 7, 7, 7, 7, 7, 7])
        self.assertEqual(only['reg'], 'E03')

    def test_connected_dips(self):
        for share, fee in [(.10, 0), (.109, 0), (.11, 10), (.1599, 10), (.16, 15), (.20, 15)]:
            self.assertEqual(f.connected_penalty(share), fee)
        for n, fee in [(20, 0), (15, 10), (12, 15), (10, 15)]:
            pair, = f.land([7, 5, 5] + [7]*(n-3))
            apart, = f.land([7, 5, 7, 5] + [7]*(n-4))
            self.assertTrue(pair['connected'])
            self.assertFalse(apart['connected'])
            self.assertEqual(pair['connected_penalty'], fee)
            self.assertAlmostEqual(apart['pts'] - pair['pts'], fee)
        mixed, = f.land([7, 5, 5, 7, 5] + [7]*12)
        self.assertEqual(mixed['connected_penalty'], 15)
        twice, = f.land([7, 5, 5, 7, 5, 5] + [7]*14)
        self.assertEqual(twice['connected_penalty'], 15)

    def test_landmine_ceiling(self):
        x = [7.5, 8, 7, 8.25, 7.75, 3, 8, 7.5, 7, 7.75, 8, 7.25]
        q, = f.land(x)
        self.assertEqual(q['pts'], 95)
        self.assertAlmostEqual(q['weighted_gap'], .65*4.25+.35*4)

    def test_landmine_strength(self):
        # Removing the sole source of spread earns full credit at either length.
        single, = f.land([7, 5, 7] + [7] * 17)
        shorter, = f.land([7, 5, 7] + [7] * 9)
        self.assertEqual(single['volatility_points'], shorter['volatility_points'])
        self.assertGreater(single['depth_points'], shorter['depth_points'])
        self.assertEqual(shorter['volatility_points'], 25)
        # At the same (capped) SD credit, greater depth still earns more.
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
        for low, high, value in [(.75, .93, 9.5), (.94, 1.16, 15.75), (1.17, 1.29, 9.5),
                                 (1.30, 1.45, 4), (1.46, 1.61, -4), (1.62, 1.77, -9.5), (2, 5, -15)]:
            self.assertEqual(f.fade_decline(low), value)
            self.assertEqual(f.fade_decline(high), value)
        self.assertEqual(f.fade_decline(.935), 15.75)
        self.assertEqual(f.fade_decline(1.295), 4)
        self.assertAlmostEqual(f.fade_decline(1.78), -9.5 - 5.5 / 23)
        self.assertAlmostEqual(f.fade_decline(1.99), -15 + 5.5 / 23)

    def test_consistency_curves(self):
        q = f.calc([8]*9 + [7]*3)['splits'][7]
        for delta, expected in [(0, 13.05), (.625, 6.525), (1.25, 0), (2.5, -13.05), (3, -13.05)]:
            signed = f.late_fade(q, 5, 5+delta, 'signed')
            self.assertAlmostEqual(signed['stability_points'], expected)
            subtract = f.late_fade(q, 5, 5+delta, 'subtract')
            self.assertAlmostEqual(subtract['gap_points'], 10.75 - (13.05 - max(0, expected)))
        with self.assertRaises(ValueError):
            f.late_fade(q, 8, 8, 'unknown')

    def test_flat_groups_earn_full_fit(self):
        x = [8] * 9 + [7] * 3
        q = f.calc(x)['splits'][7]
        perfect = f.late_fade(q, 8, 8)
        self.assertAlmostEqual(perfect['pts'], 90)
        self.assertAlmostEqual(perfect['fit_points'], 11.75)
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
        r = f.peak_rival(x, p, range(1, 10), f.BETA, f.ranked_rivals(x, p, f.BETA))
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

    def test_sd_bands_and_singletons(self):
        self.assertEqual(f.peak_uniformity([10]), 0)
        for d, expected in [(0,7.5), (.49,5), (.5,5), (.66,2.5), (.67,2.49),
                            (.88,-1), (.89,-1.01), (1.25,-3.5), (2,-3.5)]:
            self.assertAlmostEqual(f.peak_uniformity([7-d,7+d]), expected)
        # Similar means should not rescue a discordant 6.5.
        def similarity(first):
            return (7.5*f.down(abs(f.mean(first)-8),0,2)
                    + (f.peak_uniformity(first)+f.peak_uniformity([8]*3))/2)
        self.assertGreater(similarity([9,9]), similarity([9,9,6.5]))

    def test_proximity_and_extension(self):
        x = [9.25,6,6,10,10] + [5]*11
        def at(j, e):
            return f.rival_terms(x, (3,5), j, e, 0, 5, 7)
        for e in ('A1','C1','D1'):
            self.assertEqual(at(2,e)['retained'], 3)
            self.assertEqual(at(0,e)['retained'], 2)
            self.assertEqual(at(8,e)['retained'], 1)
        self.assertEqual(at(0,'A2')['retained'], 1)
        self.assertEqual(at(0,'A3')['continuity'], 0)
        x[1:3] = [8,8]
        self.assertAlmostEqual(at(0,'A2')['retained'], .8)
        x[2] = 9
        self.assertEqual(at(2,'C1-old')['before_relief'], 0)
        self.assertEqual(at(2,'C1')['before_relief'], 6)
        self.assertEqual(at(2,'C3')['continuity'], 15)

    def test_revised_c_and_d(self):
        for gap, cost in [(.5, 8), (.75, 4), (.875, 3), (1, 2), (1.001, 0)]:
            self.assertAlmostEqual(f.alternative_penalty(gap, True), cost)
        for distance, relief in [(.0999, 0), (.10, .2), (.175, .25), (.25, .3),
                                 (.4, .45), (.5, .6), (.65, .75), (.8, .9), (1, 1)]:
            self.assertAlmostEqual(f.relief_factor(distance, 2, 'D4'), relief)
            self.assertAlmostEqual(f.relief_factor(distance, 2, 'D4g'), relief)
        self.assertEqual(f.relief_factor(.1, 1, 'D4g'), 0)
        self.assertEqual(f.relief_factor(.1, 1, 'D4'), .2)
        self.assertEqual(f.relief_factor(.25, 2, 'D3'), 0)

    def test_collapse_support(self):
        for delta, expected in [(-5,1), (-4,1), (-2,.75), (0,.5), (.01,.4975), (.499,.37525),
                                (.5,-.25), (.75,-.35), (1,-.45), (1.5,-.65), (2,-.85), (3,-.85)]:
            self.assertAlmostEqual(f.collapse_support(delta), expected)
        for gap, penalty in [(0,15),(.5,15),(.75,12),(1,9.75),(1.4,5.85),(1.5,0),(2,0),(3,0)]:
            self.assertAlmostEqual(f.collapse_penalty(6,6+gap), penalty)
            self.assertAlmostEqual(f.collapse_penalty(6+gap,6), penalty)

    def test_abruptness_and_end_only_support(self):
        for margin, bonus in [(0.25, 0), (0.5, 0), (1, 3.375), (1.5, 6.75)]:
            split = dict(b=4, u=7, g=2, j=2, d=2, s=-1, A0=2-margin, ok=False)
            q, = f.collapse_candidates(dict(scores=[7]*4+[5]*2, n=6, O=7, E=5, splits=[split]))
            self.assertAlmostEqual(q['abruptness_relative_to_normal_movement'], bonus)
            self.assertAlmostEqual(q['support_points'], 11.25*(.5+1.5/8))
            self.assertAlmostEqual(q['pts'], 50+q['gap_points']+q['crash_points']+q['support_points']+bonus)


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
            'Healing Magic S1': 'Double Peak',
            'Meiji Gekken S1': 'Singular Peak',
            'Metallic Rouge S1': 'Singular Peak',
            'Naruto S1': 'Double Peak',
            'Dandadan S1': 'Heart Monitor',
            'Wistoria: Wand and Sword S1': 'Singular Peak',
        })

    def test_collapse_competes_with_fade(self):
        nabari = self.current[self.index['Nabari no Ou S1']]
        self.assertEqual(nabari['The Collapse']['abruptness_relative_to_normal_movement'], 0)
        self.assertEqual(f.grade(nabari['The Collapse']), '52.59')
        self.assertEqual(nabari['Late Fade']['b'], 18)
        fade = nabari['Late Fade']
        self.assertAlmostEqual(fade['gap_points'], 4*10.75/15.75)
        self.assertAlmostEqual(fade['support_points'], 7.0875)
        self.assertAlmostEqual(fade['stability_points'], 12.024642857143)
        self.assertAlmostEqual(fade['fit_points'], 4.19721752209)
        self.assertAlmostEqual(fade['pts'], 45 + sum(v for k, v in fade.items() if k.endswith('_points')))
        for season in (1, 2, 3):
            self.assertNotIn('The Collapse', self.current[self.index[f'Naruto S{season}']])

    def test_landmine_is_secondary(self):
        expected = {'Haruhi Suzumiya S1': '64.24', 'Haruhi Suzumiya Movie 1': '66.09',
                    'Log Horizon S1': '78.06', 'Naruto S1': '65.65', 'BlueLock S2': '56.50',
                    'Oregairu S1': '70.38'}
        matches = {}
        for i in f.order:
            self.assertNotIn('The Landmine', self.current[i])
            mine = f.data[i]['landmine']
            self.assertEqual('The Landmine' in f.newtraits(i), mine is not None)
            if mine:
                matches[f.short(i)] = f.grade(mine)
                self.assertAlmostEqual(mine['pts'], 45 + mine['depth_points'] + mine['volatility_points']
                                       - mine['connected_penalty'])
        self.assertEqual(matches, expected)
        i = self.index['Naruto S1']
        self.assertEqual(f.head(i, self.current[i]), 'Double Peak')
        mine = f.data[i]['landmine']
        self.assertEqual(mine['reg'], 'E02, E11, E20, E31')
        self.assertEqual(mine['min_gap'], 1.75)
        self.assertAlmostEqual(mine['depth_points'], 16.9)
        self.assertAlmostEqual(mine['volatility_points'], 3.75115916)
        self.assertEqual(mine['sd_before'], f.data[i]['S'])
        self.assertAlmostEqual(mine['sd_after'], 1.376931998)

    def test_movement_and_spread(self):
        s = f.data[self.index['Log Horizon S1']]
        self.assertAlmostEqual(s['A'], 25.25 / 24)
        self.assertAlmostEqual(s['S'], 1.177879450538127)
        self.assertAlmostEqual(s['landmine']['sd_after'], .81093075885)
        self.assertAlmostEqual(s['landmine']['weighted_gap'], 2.556)
        self.assertAlmostEqual(s['landmine']['volatility_points'], 22.5)

    def test_fade_modes(self):
        variants = {m: f.runset(fade_mode=m) for m in f.FADE_MODES}
        for alt in variants.values():
            self.assertFalse(f.wins(self.current, alt))
        for title, scores in [('Nabari no Ou S1', ['71.04','70.01','71.04','70.52']),
                              ('BlueLock S1', ['63.57','57.26','63.57','65.50']),
                              ('Haruhi Suzumiya S2', ['58.17','45.12','54.26','62.51']),
                              ('Sakamoto Desu Ga? S1', ['54.78','49.99','54.78','51.77'])]:
            i = self.index[title]
            self.assertEqual([f.grade(t[i]['Late Fade']) for t in variants.values()], scores)
        self.assertEqual(self.current[self.index['BlueLock S1']]['Late Fade']['b'], 17)
        self.assertEqual(f.head(self.index['BlueLock S1'], self.current[self.index['BlueLock S1']]),
                         'Heart Monitor')

    def test_peak_alternatives(self):
        i = self.index['Wistoria: Wand and Sword S1']
        options = {}
        f.runset(height=.75, candidates=options)
        self.assertIn('E01–E02 + E07', [q['reg'] for q in options[i]])
        self.assertEqual(self.current[i]['Singular Peak']['reg'], 'E07')
        self.assertEqual(self.current[i]['Singular Peak']['height_adjustment'], 7.5)
        vampire = self.current[self.index['The Vampire Dies S1']]['Singular Peak']
        self.assertEqual(vampire['height_adjustment'], -5)
        self.assertEqual(f.grade(vampire), '48.95')

    def test_experiments(self):
        i = self.index['Naruto S1']
        h = self.index['Healing Magic S1']
        v = self.index['Vinland Saga S2']
        with self.assertRaises(ValueError):
            f.runset(experiment='B')
        for e in f.EXPERIMENTS:
            options = {}
            table = f.runset(experiment=e, candidates=options)
            self.assertEqual(sum(map(len, options.values())), 216)
            schedule = f.NO_COVERAGE.get(e, f.C_CONTROLS.get(e, e))
            diffs = {f.short(j) for j in f.wins(self.current, table)}
            if e in ('E1', 'E2', 'E3'):
                self.assertEqual(diffs, {'Metallic Rouge S1', 'Takt op.Destiny S1'})
            elif e == 'E4':
                self.assertFalse(diffs)
            elif schedule in ('A3','C3','D3','D4','D4g'):
                self.assertEqual(diffs, {'Log Horizon S2', 'Naruto S1'})
            else:
                self.assertEqual(diffs, {'Log Horizon S2'} if schedule.endswith('1') else set())
            first = 'E12' if schedule in ('D3','D4','D4g') else 'E16'
            self.assertEqual(table[i]['Double Peak']['reg'], first+'–E19 + E27–E29')
            if schedule in ('A3','C3','D3','D4','D4g'):
                self.assertEqual(table[v]['Double Peak']['reg'], 'E08–E10 + E21–E23')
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
                    if schedule in ('D','D1','D2','D3') and r['distance'] <= .25:
                        self.assertEqual(r['factor'], 0)
                self.assertAlmostEqual(best['parts']['similarity'],
                                       best['within_similarity']+best['between_similarity'])

    def test_transfer_coverage(self):
        i = self.index['Naruto S1']
        for e, expected in [('E0', '70.40'), ('E1', '75.40'), ('E2', '75.40'),
                            ('E3', '75.62'), ('E4', '75.40')]:
            options = {}
            table = f.runset(experiment=e, candidates=options)
            self.assertEqual(f.grade(table[i]['Double Peak']), expected)
            for rows in options.values():
                for q in rows:
                    self.assertNotIn('coverage', q['parts'])
                    self.assertEqual(q['coverage_fee'], 0)
            if e == 'E4':
                self.assertEqual(table[i]['Double Peak']['parts']['complete_edges'], 5)
                self.assertEqual(table[self.index['Erased S1']]['Triple Peak']['parts']['complete_edges'], 0)
                self.assertEqual(f.grade(next(q for q in options[i] if q['reg'] == 'E16–E19 + E27–E29')), '72.35')

    def test_old_and_trimmed_windows(self):
        i = self.index['Naruto S1']
        self.assertEqual(f.grade(f.runset(experiment='D3')[i]['Double Peak']), '73.08')
        self.assertEqual(f.head(i, f.runset(uniformity=0)[i]), 'Heart Monitor')
        options = {}
        f.runset(candidates=options)
        self.assertEqual(len(options[i]), 38)
        old = next(q for q in options[i] if q['reg'] == 'E12–E19 + E27–E29')
        self.assertEqual(f.grade(old), '70.62')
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
