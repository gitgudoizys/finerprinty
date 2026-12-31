from dec31 import *
from pathlib import Path
from lxml import html
from html import escape as esc
qa=[]
def addq(title,q,ans):
 qa.append((title,q,ans))
addq("One outside episode is enough",'''hm, i understand the haruhi situation now, this is a mistake in the program. "The old exclusivity score asks “Is there another qualifying streak?” S1 has several nearby highs, but none lasts long enough to count." - let's change how long one has to be to count into literally just 1 episode that's within a 1.0 point margin of the lowest point of the peak (so, for example, if the peak is "8.0, 9.0, 9.0" and there's an episode outside of this peak rated 7.0, twin peaks loses some strength - maxes out on the lost strength once the episode rated outside of that peak is rated 8.0 (so, a 0 point difference from the lowest rating of the peak). "Exclusivity adds 15 whenever only one streak survives. That makes it effectively a fixed bonus." - we need to assign minus points for non-exclusive peaks.''',
'''The original draft already said one high episode could weaken exclusivity. The old Singular Peak calculation ignored it because it looked only at other qualifying streaks. Double Peak did have a separate comparison with outside scores, but it compared peak maxima. The new test uses the lowest score inside the selected peaks.

I kept the size needed to form a peak separate from the size needed to challenge one. I excluded all selected peaks, then compared the highest remaining score with the lowest score inside any selected peak. The strongest rival sets one deduction. This keeps the two intended peaks from penalizing one another.

I tried a 3-point loss exactly 1.00 below the minimum and a 15-point loss at or above it. In between, every quarter point closer costs another 3. The amount is provisional. The limit and the reference score follow your example.

For this test I removed the old positive exclusivity points and replaced the previous flat outside-high deduction. I kept the 10-point penalty above 50% combined peak coverage. In your 9s / 2s / isolated 8 example the 8 costs 3 points. It cannot create a third peak under the 12% rule. Scores can now fall below the old starting points. No points are deducted twice for the same outside high.

Haruhi S1 has a 6.50 minimum and a 7.25 outside high. It loses 15. S2 also has a 6.50 minimum, with 6.25 outside, so it still loses 12. The new rule distinguishes them by only three penalty points. S2’s broad Shooting Star remains first at 89.60. That is a different test.

The biggest side effect is Healing Magic S1. Double Peak loses 15 former bonus points and takes a 12-point deduction. At 68.04 it loses to False Dawn at 80.09. Preserving the old score scale and only changing the deduction leaves Double Peak ahead at 83.04. I would review this before changing the scoring scale permanently.''')
addq("Haruhi’s starting line",'''"Haruhi S1 is 0.696 above the starting line out of a possible 1.75" what defines the starting line...?''',
'''The draft sets a minimum height of 0.75 above the season average. That is a design choice. The scores determine the season average, so the actual starting rating varies by show.

For S1 the mean is 6.3036. Add 0.75 to get the starting rating of 7.0536. E03–06 average 7.75, which is 0.6964 above that line. Full height credit starts 2.50 above the season average. The distance between minimum and full credit is 2.50 − 0.75 = 1.75. The streak traveled 0.6964 / 1.75 = 39.8% of that distance. It gets 39.8% of the 15 height points, or 5.97.

The separate 6.25 floor decides which episodes belong together. The 7.0536 target decides whether the group average is high enough. The 6.50 inside minimum determines exclusivity in this test.''')
addq("Late Fade · checklist only",'''late fade - remind me to check when exactly this happens, i'm thinking it'd be fine to isolate it to the end and whether the end drops from the rolling avg irregardless of the middle.''',
'''The full trial looks at a completed run after at least two thirds have passed, with at least two scores on both sides. The later average must drop by at least 1.25. The middle cannot trail the opening by more than 1.00 in the trial, originally 0.50. The final quarter must trail the middle by at least 0.75. A qualifying late Collapse blocks Late Fade.

The first score after the break must be no higher than the preceding score or the recent median. Each side needs at least two supporting scores. At least half the earlier scores must reach the tail mean plus 0.50, and at least two thirds of the tail must fall at or below the earlier mean minus 0.50.

Only Haruhi S1 qualifies, after E10 at 64.86. The first ten average 6.775 and the last four average 5.125. That is a 1.65 drop. Nine of ten early scores and three of four late scores support it. The competing Collapse is after E08, before the late window.

Review idea for later • Compare each possible ending with the running average just before it begins. Freeze that average while testing that ending, so a low episode cannot lower its own benchmark. Decide whether the decline should persist through the finale. I left the rule unchanged and kept this on the checklist.''')
addq("Withdrawing the repeated-crash penalty",'''i think we remove the "i think two separate colapses should constitute heartbeat or something volatility-coded instead of the collapse.", it was a silly idea by me. hopefully this doesn't give Goblin Slayer S2 collapse back.''',
'''Goblin Slayer S2 still has no Collapse. I removed only the deduction for an earlier recovered crash. The earlier-low and rebound checks still apply.

After E07 the proposed lower average is 5.95. E04 and E05 are already 5.50 each. E09 also recovers to 7.50, above the 7.214 rebound limit. After E09, the later mean is 5.917 and the earlier pair still disqualifies it. E11 rebounds to 7.00 against a 6.833 limit.

Dandadan regains Collapse at 90.00 against Heart Monitor at 89.78. Nabari regains Collapse at 63.82. Its old 50.00 was the trial’s minimum after the deduction. Neither change affects Post-climax Hangover.''')
addq("When two volatility patterns are close",'''if both heart monitor and death throes are present, prioritize death throes. and if both heart monitor and sawtooth are there, prioritize sawtooth. of course, only if their power levels are comparable.''',
'''I tried a five-point margin. If Heart Monitor leads one of those patterns by five or less, put the more specific pattern ahead of it without altering the points. A different stronger winner keeps its place.

On Goblin Slayer S2, Death Throes at 81.88 moves above Heart Monitor at 83.70. The difference is 1.82. False Dawn still wins at 91.42. Naruto S2 already has Sawtooth ahead 84.83 to 81.34. Naruto S3 already has it ahead 72.55 to 65.35. No winner changes from this priority alone.''')
addq("Staircase first",'''yeah, i guess we just prioritize staircase when it's shown.''',
'''I put a qualifying Staircase first regardless of point order. Only In/Spectre S2 qualifies. It already won under the narrower Review 2 priority. E01–02, E03–08 and E09–12 average 4.125, 6.417 and 8.063. Staircase keeps its 78.19 points even though Late Bloomer has 79.78.''')
addq("Where you suggested Landmine",'''landmine doesn't seem to qualify anywhere, remind me which shows i recommended it in.''',
'''You named Log Horizon S1, Next Senki Ehrgeiz S1 and Vatican Miracle Examiner S1. The trial still gives it to zero of 39. Haruhi’s movie came up in my separate sensitivity test. It was not one of your nominations.

Log Horizon S1 • E22–23 score 2.75 and 2.25. Removing both leaves spread 0.811 against a 0.75 ceiling. E24 at 4.25 is 1.50 below the remaining median of 5.75. The tolerance is 1.00.

Next Senki • E04 at 6 is only 1.75 below the remaining median and 0.25 below the next-lowest score. It needs 2.50 and 1.50 respectively. This is the weakest Landmine case of the three.

Vatican • E08 at 3.50 is 2.00 below the median and 1.25 below the next low. The looser test in Review 2 lets it win. Log Horizon also qualifies under that test but still loses to Collapse.''')
addq("How short should a peak be?",'''can you send me everything i stated on twin peaks or double peaks and the length of the peaks needed and so on? i want to reevaluate whether peaks should be able to be shorter after all. it's because of log horizon s2 and wistoria.''',
'''Your original comments are collected below, including the related Shooting Star examples. The draft started at two consecutive scores. Your later 12% proposal became a minimum of 12% rounded up, with a two-episode minimum retained from the draft. That rounding and floor were simulation choices.

Log Horizon S2 • E01–03 and E22–23 last three and two episodes. With 25 scores, 12% requires three. Reducing that to 8% requires two. Double Peak returns at 53.86. The extra E05–06 streak is too weak to make it Triple.

Wistoria • The floor is 6.25. E01–02 average 7.125 and their surplus is 1.75, enough to count. As the only peak they touch the opening, so they cannot be Singular. E07 at 8.75 sits between 6.25 and 4.75. It lasts one episode. Allowing singles produces Double Peak at 50.06 because the opening pair also qualifies.

I would try 8% rounded up with a two-episode minimum first. It recovers Log Horizon S2 without bringing back Nabari’s two short peaks. It also revives the short Log Horizon S1 peak and changes both Naruto S1 and S2 peak matches. If you want only Wistoria E07, changing length alone cannot do that. You would also need a way to distinguish a dominant spike from a weaker opening pair.''')
addq("Naruto S1 · the four 10s and the lost Collapse",'''for naruto s1, can you analyze why a double peak of e16-19 + e27-29 doesn't form? purely out of curiosity, don't worry, all is working as it should. also, how exactly did it lose collapse?''',
'''At 35 episodes the minimum is five because 12% of 35 is 4.2. Both proposed pieces are short, at four and three. More importantly, the finder takes the whole uninterrupted run above 7.50. E12–15 are 9, 8, 7.75 and 9. They connect directly to the four 10s at E16–19. E20 at 3 finally ends the streak. The program never chooses a smaller interval inside it. Even at 8% the result is E12–19 plus E27–29. E26 at 6.50 splits the second stretch.

The old 74.82 Collapse after E29 compared 7.586 before with 6.208 after. E01–02 at 6 and 3.50 are both below 6.208. E10–11 and E20–21 also qualify as earlier low pairs. The alternative after E30 has the same issue and E32 rebounds to 7.75, above 7.042. Those checks reject both breaks outright, independently of the withdrawn crash penalty.''')
addq("Next Senki · the tied boundary",'''for next senki, i don't like how e6 and e7 are both 7.75, yet e7 gets into the shooting star range and e6 does not. something something exclusivity. i think just make sure that shooting star ranges don't have a similar score on its outer edges. I really like singular peak here as well.''',
'''The old window always takes four episodes. E06–09 averages 7.8125, only 0.229 above the stronger side. E07–10 averages 8 and leads by 0.875. It cleared the 0.75 hurdle by choosing the second 7.75 as its starting point.

I required each inside edge to beat its immediate outside neighbor by at least 0.50. The left gap is zero and the right gap is exactly 0.50. No alternative window survives. Singular Peak E09–11 wins at 43.35 as the only survivor. Its highest outside score is 7.75 against a peak minimum of 8, so it still takes a 12-point deduction.

Vinland Saga S2 also loses a secondary Shooting Star match. Its left edge E05 is 6.50, below E04 at 7. Heart Monitor still wins. A 0.25 boundary margin gives the same results across all 39.''')
addq("Yahari / Oregairu S2",'''For Yahari S2, why no Double Peak?''',
'''The first group, E02–04, is 8.25, 9 and 8.25. Its average is 8.50. The season average is 7.875, so the required average is 8.625. It misses by just 0.125. Its length, total surplus of 3 and the 1.25 dip to E05 all pass.

E06–09 average 8.9375 and clear the threshold. That leaves one qualifying peak. A height requirement of 0.625 instead of 0.75 would admit the first group. Shortening the minimum length will not help here.''')
addq("Spice and Wolf S2",'''why did Spice and Wolf S2 lose 2nd wind?''',
'''Two independent checks reject the only previously valid split. E01–02 average 6.50. E03–12 average 7.50. The first jump is 1.25 and the mean gain is exactly 1.00. This earned 60.80 in Draft 1.

The full trial requires 20% of 12 episodes before the break, rounded up to three. Two episodes are only 16.7%. Even at a 14% minimum, the later scores must avoid two consecutive episodes below the old average plus 0.50. E08 and E09 are both 6, below 7. No later split passes. Removing either one of the two checks alone cannot restore it.''')
addq("Heart Monitor · quiet stretches in Nabari",'''let's penalize heartbeat for shows with "quiet" parts (so, if half of the show is very volatile but the rest has no volatility, it should be penalized slightly). we need to check whether this changed anything for nabari no ou''',
'''I compared average episode-to-episode movement in the two halves. I ignored the jump between halves and put any extra episode in the second half. If the quieter half averages at least 1.14, deduct nothing. Otherwise deduct five times the fraction missing from 1.14. A completely flat half costs five points. This is a first test and can miss a quiet stretch spanning the midpoint.

Nabari averages 1.583 in E01–13 and 0.646 in E14–26. The quiet half loses 2.17 points. Heart Monitor falls from 63.41 to 61.24. The quiet change alone hands the win to Shooting Star. Restoring Collapse separately changes who wins.

Only Meiji Gekken and Oregairu S1 also lose points, by 0.89 and 0.25. Neither winner changes. With the earlier-crash deduction already withdrawn, adding the quiet deduction changes no headline across the 39 runs.''')
addq("The Vampire Dies in No Time S1",'''for vampire s1, how come e1 isn't a second peak?''',
'''E01 is 7.50. The floor is 6.375, and E02 at 6.50 is also above it. The program therefore groups them. Their mean is 7.00 against a required 7.25. Their surplus is the sum above the floor, 1.125 + 0.125 = 1.25, short of 1.50.

E01 alone would pass the average test but still has only 1.125 surplus. Even a one-episode minimum does not make it a second peak. It does count as a rival to E06–07 because 7.50 exceeds that peak’s lowest score of 7.25.''')
addq("Where the calculations happen",'''all things considered, i'm quite pleased. tell me, does the html program itself make these calculations, or are you making them locally and then mapping them out into the html? also, when answering my questions, please answer them in order and with my statement also included so i know what you're referring to.''',
'''I ran the formulas locally in Python against the parsed scores, then generated the report. I checked the delivered Review 2 HTML. It has no script elements. The tables, explanations and SVG charts already contain the results. The browser handles links, expandable panels and checkboxes. Updating Anime.txt will not recalculate that file.

This companion also contains precomputed comparisons. The repository’s live visualizer has separate code. I did not change it or commit any of these experiments.''')
extra="""we need to tweak twin peaks so that in a situation where for example we have "9.0, 9.0, 9.0, 2.0, 2.0, 2.0, 2.0, 9.0, 9.0, 9.0, 2.0, 8.0, 2.0", the 2nd peak of 9s isn't taken because there's a well defined peak outside of it (2.0, 8.0, 2.0). Basically, if there's a set of high scores surrounded by small scores within a 1.0 point difference from the ratings in the peaks then twin peaks should lose strength."""
unify="""i want to change twin peaks, mountain ridge, and shooting star. I want these three conjoined into a single archetype, called "X Peak", where "X" is replaced by number of peaks found. So, right now in an installment like Vampire Dies in no Time, Shooting Star might find e6-7 and match based on that. I want now the match to be "Singular Peak". Mountain range matches change to "Triple/Quadruple... Peak", but in terms of formula would be the same. Twin Peaks become Double Peak", otherwise stays the same. The new "Shooting Star" will do, as I previously described, looking for a 33% of the show higher than the other 66% (but it cannot involve the first 15% of the beginning or end)."""
archive=[('Earlier comparison with Collapse · later withdrawn',quotes[23][0]),('Spice and Wolf S2 · initial reaction',quotes[25][0]),('Angel Beats · combined length',quotes[15][0]),('BlueLock · nearby highs',quotes[19][0]),('Goblin Slayer S1 · several peaks',quotes[21][0]),('The isolated 8 between two lows',extra),('Haruhi S1 and S2 · the former Shooting Star',haruhi),('In/Spectre S1 · peak boundaries',quotes[7][0]),('Log Horizon S1 · middle-third coverage',quotes[35][-1]),('Nabari no Ou',quotes[28][-1]),('Naruto S1 · unequal lengths',quotes[3][-1]),('Next Senki · protecting the ending',quotes[11][0]),('Yahari S2 · other highs',quotes[38][0]),('Spice and Wolf S2 · the later pair',quotes[25][1]),('12% per peak',quotes[13][0]),('X Peak and the separate Shooting Star',unify),('Vinland Saga S2 · a single high',quotes[2][0]),('Wistoria',quotes[33][0])]
archive.extend([(f'Latest message · {qa[n-1][0]}',qa[n-1][1]) for n in (1,8,9,10,11,14)])
archdraft=Path('upload/Fingerprint-Formula-Review(1).txt').read_text()
archdraft=archdraft[archdraft.index('  Draft streak finder.'):archdraft.index('A16 The Landmine\n',archdraft.index('  Draft streak finder.'))].strip()
def table(headers,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(str(v))+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(str(v))+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def para(text):return '<p>'+esc(text)+'</p>'
def box(text):return '<blockquote>'+esc(text)+'</blockquote>'
def tag(t,i):
 z=t[i]
 return head(i,z)+(' '+grade(next(iter(z.values()))) if z else '')
def groupwords(seq):return ''.join('<h4>'+esc(k)+'</h4>'+box(v) for k,v in seq)
def details(t,body,op=False):return '<details'+(' open' if op else '')+'><summary>'+esc(t)+'</summary>'+body+'</details>'
def pname(z,i):
 return next((k+' '+v['reg']+' · '+grade(v) for k,v in z[i].items() if 'Peak' in k),'None')
t=runset();b=base()
out=['''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fingerprint review 03 · Questions and peak lengths</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#edf3f1;color:#183146;font:16px/1.55 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main,nav div{max-width:1000px;margin:auto}nav{background:#173a4d;position:sticky;top:0;z-index:1}nav div{display:flex;align-items:center;gap:24px;overflow:auto;padding:13px 20px}nav a{white-space:nowrap;color:white;text-decoration:none;font-size:14px}nav a:first-child{font-weight:700;margin-right:auto}a{color:#09695e;text-underline-offset:3px}
section,header{padding:28px 40px;margin:16px auto;background:white;border-radius:10px;scroll-margin-top:65px}section:target{box-shadow:0 0 0 2px #65b5a7}h1,h2,h3,h4,p{margin:0 0 12px}h1,h2{letter-spacing:-.035em;line-height:1.15}h1{font-size:clamp(28px,4vw,40px)}h2{font-size:26px}h3,h4{margin-top:20px;color:#075c56}.tag{color:#0a7067;text-transform:uppercase;font-size:12px;letter-spacing:1.6px;font-weight:700;margin-bottom:9px}blockquote{background:#f0f5f6;border-left:3px solid #3b8584;padding:13px 17px;margin:10px 0 18px;white-space:pre-wrap;overflow-wrap:anywhere}small,.muted{color:#4a6572}table{border-collapse:collapse;width:100%;font-size:14px;min-width:525px}td,th{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid #d6e5e0}th{background:#193b50;color:white}td:first-child{font-weight:600}tr:nth-child(even){background:#f1f7f5}.scroll{overflow:auto;margin:12px 0 18px}.idx{display:grid;grid-template-columns:1fr 1fr;column-gap:18px}.idx a{font-size:14px;text-decoration:none;border-bottom:1px solid #cfe0de;padding:8px 0}details{padding:13px 16px;background:#f8fbfa;border:1px solid #d5e3e0;margin:12px 0;border-radius:5px}summary{cursor:pointer;color:#086158;font-weight:650}details[open]>summary{margin-bottom:12px}pre{font:14px/1.5 system-ui;white-space:pre-wrap}.idea{padding:12px 15px;background:#fff4e6;border-left:4px solid #bf733b}.up{font-size:13px}.up a{margin-right:20px}p:last-child{margin-bottom:0}
@media(max-width:680px){section,header{padding:18px 14px;border-radius:0}.idx{display:block}.idx a{display:block}nav div{gap:15px;padding:12px}h2{font-size:23px}body{font-size:15px}}@media print{nav,.up{display:none}body{background:white;color:black}section,header{padding:0}h2,h3,h4{break-after:avoid}tr,blockquote{break-inside:avoid}details{padding:0}th{color:black}}
</style></head><body><nav><div><a href="#start">Review 03</a><a href="#q8">Peak length</a><a href="#archive">Your peak notes</a><a href="#q13">Nabari</a><a href="#results">All 39 shows</a></div></nav><main>
<header id="start"><div class="tag">31 December 2026 · 39 installments · 636 scores</div><h1>Which peaks count?</h1><p>Your questions in order, followed by every match in the revised simulation. The comparison starts from the full trial in Review 2. Its optional four extra changes are excluded. The repository and the previous review are unchanged.</p><p class="idea">The main test keeps the 12% length rule. The size of the deduction, five-point priority margin, 0.50 boundary gap and quiet-half scale are test settings. The shorter lengths are separate comparisons.</p><div class="idx">''']
out.append(''.join(f'<a href="#q{n}">{n:02} &nbsp; {esc(q[0])}</a>' for n,q in enumerate(qa,1))+'</div></header>')
for n,(title,q,ans) in enumerate(qa,1):
 out.append(f'<section id="q{n}"><div class="tag">Your question &nbsp; / &nbsp; {n:02} of 15</div><h2>{esc(title)}</h2>'+box(q))
 for j,part in enumerate(ans.split('\n\n')):
  out.append(para(part))
  if n==1 and j==2:
   out.append(table(['Outside score','Distance below 8.00','Deduction'],[['6.99','1.01','0'],['7.00','1.00','−3'],['7.25','0.75','−6'],['7.50','0.50','−9'],['7.75','0.25','−12'],['8.00 or higher','0 or less','−15']]))
  if n==1 and j==4:
   out.append(table(['Local peak score','Draft 1','Review 2 full trial','Without old bonus','New penalty','Result'],[['Haruhi S1','71.32','56.32','56.32','−15','41.32'],['Haruhi S2','83.17','83.17','68.17','−12','56.17']]))
  if n==8 and j==0:
   out.append('<p><a href="#archive">Jump to the full collection of your peak comments</a></p>')
   out.append(table(['Length rule','Log Horizon S2','Wistoria','Runs with X Peak','New winners vs. 12%'],[[k,tag(runset(k),36),tag(runset(k),33),sum(any('Peak' in v for v in runset(k)[i]) for i in order),listi(wins(runset(k),t)) if k!='12%' else 'Baseline'] for k in ['12%','8% / 2','8%','2 eps','1 ep']]))
   out.append('<p class="muted">12% retains a two-episode minimum. 8% / 2 means 8% with a two-episode minimum. 8% alone allows one episode on short runs. All percentages round up. The last two rows replace the percentage with a fixed minimum.</p>')
  if n==13 and j==1:
   out.append(table(['Nabari','Collapse','Heart Monitor','Shooting Star','Winner'],[[name,*(grade(z[28][k]) for k in ('The Collapse','Heart Monitor','Shooting Star')),head(28,z[28])] for name,z in [('Review 2',b),('Only quiet halves',runset(quiet=True,cut=False,neg=False,edge=0,priority=0)),('Only restore Collapse',runset(quiet=False,cut=True,neg=False,edge=0,priority=0)),('All changes',t)]]))
 if n==3:out.append('<p class="idea"><label><input type="checkbox"> Revisit Late Fade. Test each final stretch against the average through the preceding episode, without a middle-window restriction.</label></p>')
 if n==7:out.append(details('Your three original Landmine comments',groupwords([(short(i),quotes[i][-1]) for i in [35,11,32]])))
 if n==8:
  out.append(details('Every change of qualifying peaks under shorter minimums',''.join('<h4>'+k+'</h4>'+table(['Installment','At 12%','Under this alternative'],[[short(i),pname(t,i),pname(runset(k),i)] for i in changed(runset(k),t)]) for k in ['8% / 2','8%','2 eps','1 ep'])))
 out.append('<p class="up"><a href="#start">All questions</a><a href="#results">Compare results</a></p></section>')
out.append('<section id="archive"><div class="tag">Reference &nbsp; / &nbsp; Original wording</div><h2>Your peak comments</h2><p>Earlier comments in conversation order, followed by the related questions from this latest message. The old name Shooting Star referred to what is now Singular Peak. The original proposal is included separately.</p>')
out.append(details('Original draft · streak finder and A13–A15 from your text file','<pre>'+esc(archdraft)+'</pre>'))
out.append(groupwords(archive)+'</section>')
out.append('<section id="results"><div class="tag">Results &nbsp; / &nbsp; Main 12% trial</div><h2>Four winners change</h2>')
out.append(table(['Installment','Review 2 full trial','Revised test'],[[short(i),tag(b,i),tag(t,i)] for i in wins(t,b)]))
out.append(para('The front-runner changes in four installments. Only two change their set of matches. Next Senki and Vinland S2 lose Shooting Star. Total primary matches fall from 86 to 84. In 19 installments a score or a qualifying match changes. Secondary traits and fallback rules stay as before.'))
out.append(details('Check the exclusivity score against the lowest episode inside each peak',table(['Installment','Local peaks','Inside low','Outside high','New deduction','Width deduction','Revised points'],[[short(i),q['reg'],F(q['weak']),F(q['top']),F(q['deduction']),str(10 if 2*q['qty']>data[i]['n'] else 0),grade(q)] for i in order for q in t[i].values() if 'weak' in q])))
out.append('<h3>All primary matches, in display order</h3><p>The first listed match wins. Priority can place a lower score first. A fallback has no points. Each table uses the original episode scores.</p>')
out.append(table(['Installment','Review 2 full trial','Revised test'],[[short(i),show(b,i),show(t,i)] for i in order]))
out.append('<p class="muted">Analyzed locally from the same Anime.txt snapshot as Review 2, revision ef13484 of gitgudoizys/anime-review-claude22, and Fingerprint-Formula-Review(1).txt. This report contains no live connection to the repository.</p><a href="#start">Return to the questions</a></section></main></body></html>')
st=''.join(out)
doc=html.fromstring(st)
for link in doc.xpath('//a'):assert len(doc.xpath('//*[@id="'+link.get('href')[1:]+'"]'))==1
assert len(qa)==15 and len(archive)==24 and len(doc.xpath('//article'))==0
assert len(doc.xpath('//section[@id="results"]/div[last()]/table/tbody/tr'))==39
assert all(doc.xpath('//section[@id="q'+str(n)+'"]/blockquote')[0].text_content()==q[1] for n,q in enumerate(qa,1))
assert all(doc.xpath('//section[@id="archive"]/blockquote')[i].text_content()==q[1] for i,q in enumerate(archive))
assert len(wins(t,b))==4 and len(changed(t,b))==2
Path('Fingerprint-Review-3.html').write_text(st)
