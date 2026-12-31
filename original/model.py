from mathnotes import *
from html import escape
from decimal import Decimal,ROUND_HALF_UP
def F(v):return str(Decimal(str(v)).quantize(Decimal("0.001"),rounding=ROUND_HALF_UP)).rstrip('0').rstrip('.')
repo='https://github.com/gitgudoizys/anime-review-claude22/blob/ef13484441c71456d2da1088b83249da187f99a3/'
keyids=[27,10,29,3,22,28,35,8,23,25,6]
def short(i):
 return data[i]['id'].replace('The Melancholy of Haruhi Suzumiya','Haruhi Suzumiya').replace('Yahari Ore no Seishun Rabukome wa Machigatteiru','Oregairu').replace('The Wrong Way to Use Healing Magic','Healing Magic').replace('Akashic Records of Bastard Magic Instructor','Akashic Records').replace('The Vampire Dies In No Time','The Vampire Dies').replace('Cyberpunk: Edgerunners','Cyberpunk').replace('Meiji Gekken: 1874','Meiji Gekken').replace('I May Be A Guild Receptionist...','Guild Receptionist')
order=sorted(range(len(data)),key=lambda i:(short(i).split(" S1")[0].split(" S2")[0].split(" S3")[0].replace(" Movie 1","").lower(),data[i]["season"].startswith("Movie"),data[i]["season"]))
def name(i):return data[i]['title']+'  /  '+data[i]['season']
def grade(q):return f'{q["pts"]:.2f}' if q['id'] else '—'
def old(s):
 return '   ·   '.join(f'{p[0]} {p[1]:.4f}' for p in s['matches']) or 'Mixed run (no scored match)'
def info(i):
 s=data[i];x=s['scores'];n=len(x);k=s['k'];t=checks[i];tot=t['total'];winner=s['new'][0]['name']
 headline=f'{winner} stays first in {t["wins"][winner]}/{tot} edits.' if s['all'] else f'Mixed run remains in {t["wins"][winner]}/{tot} edits.'
 return f'{n} scores. Mean {F(s["M"])}. Population spread {F(s["S"])}. Average absolute change {F(s["A"])}. Correlation with episode number {fmt(s["r"])}. Opening ({ran(1,k)}) {F(s["O"])}  ·  Middle ({ran(k+1,n-k)}) {F(s["C"])}  ·  Ending ({ran(n-k+1,n)}) {F(s["E"])}.',headline
def rankings(i):
 s=data[i];check=checks[i];lines=[]
 for rank,q in enumerate(s['new']):
  a=q['id']
  if not a:continue
  lo,hi,ws=rules[a]
  lines.append([f'{aid(a)}   {names[a]}',grade(q),f'{lo}–{hi}',span(q),f'{check["keep"].get(str(a),0)}/{check["total"]}'])
 return lines
def misses(i):
 s=data[i];return [[aid(a)+'   '+names[a],reasons(s,a)] for a in range(1,22) if a not in [q['id'] for q in s['new']]]
def plotdesc(s):
 x=s['scores'];n=len(x);k=s['k'];return ' • '.join(ran(j+1,min(j+12,n))+'   '+', '.join(fmt(v) for v in x[j:j+12]) for j in range(0,n,12))
def floorline(s):
 x=s['scores'];k,groups,ps=peaks(x)
 return f'Peak floor {fmt(k)} is the smaller of 7.50 and the median. A streak needs ≥2 consecutive scores strictly above it, mean ≥{fmt(s["M"]+.75,4)}, and ≥1.50 total surplus above the floor.'
def fall(s):
 x=s['scores'];return f'Mixed run. None of the 21 patterns passes. The Strong Run fallback needs a mean ≥8 and ≥80% of scores at 8 or above. This run has {sum(v>=8 for v in x)}/{len(x)} at 8 or above.'
def caption(q):
 a=q['id'];lo,hi,w=rules[a]
 return f'{aid(a)}   {q["name"]}   ·   {q["pts"]:.2f} points'
def formula(q):
 lo,hi,w=rules[q['id']]
 return f'Start at {lo}. Each row adds {hi-lo} × weight × factor. Total added {q["pts"]-lo:.2f} of {hi-lo} available points.'
how='Read the scale from zero credit to full credit. Between the endpoints, the factor changes in a straight line. Outside them it stays at 0 or 1. “Direct” uses the raw fraction. Weights divide the available points. Totals use unrounded values.'
cols=['Component','What the raw value measures','Raw','Scale','Factor','Weight','Points']
rcols=['Draft match, strongest first','Points','Range','Evidence','Kept']
testexplain='Kept counts edits where this pattern still qualifies, even if another pattern wins. Each edit changes one original score by ±0.25 within 0–10.'
faq=[
('Second Wind  /  A05','A lift before two thirds of the run. The new mean must rise by at least 1.00. The first new score must rise ≥0.75 from the previous one and ≥0.50 from the recent median. The ending must average ≥0.50 above the pre-break mean. Dips in between can pass. BlueLock S2 clears this after E06.'),
('Late Bloomer  /  A06','A lift at or after two thirds in a completed run. The mean rises ≥1.00. The ending must beat both the opening and middle by ≥0.75. A gradual lift can pass without a sharp jump. In/Spectre S2 qualifies after E08 of 12, exactly two thirds. A different, earlier break earns Second Wind.'),
('Clutch Finisher  /  T02','An independent trait about repeated arc endings. It requires at least three real arcs with at least two scored episodes each. In at least two thirds, the last score must beat that arc’s preceding average by ≥0.75. It earns no headline points. In/Spectre S2 has no recorded arcs to support it.'),
('Final Boss  /  A12','One exceptional finale in a completed run. It must beat the previous mean by more than 1.55 and the previous best by more than both 0.75 and 1.25 times the usual move before the finale. It needs no sustained late stretch. No installment passes.'),
('Slow Burn and Gentle Rise  /  A03 and A01','Both measure a distributed rise across three windows. Each part must supply at least 15% of the total and correlation with episode number must reach +0.45. Gentle covers 0.75 through 1.33, Slow Burn more than 1.33. The names describe net change. A sharp jump can coexist with those averages.'),
('Staircase  /  A10','Three or more stable levels with at least two distinct rises. It tests the entire sequence. A05 and A06 each test a single break. Currently all passing patterns compete on points. In/Spectre S2 demonstrates why the distinction matters.')]
issues=[
('Meiji Gekken and Cyberpunk','Keep the removal of Slow Burn for both. Decide whether “Gentle” should describe the size of a net change, the smoothness of the path, or both. Meiji’s E07 jump coexists with Gentle Rise at 50.44.'),
('Haruhi Suzumiya S1','Check whether the 15% rule is too strict for declines that gather speed late. Keep the E08–12 slide, the E13 rebound and the two-half difference visible when weighing Long Goodbye against Heart Monitor.'),
('Late Bloomer versus other finishes','Keep the distinction between an earlier break, a sustained late lift, repeated arc endings and a single exceptional finale clear. Decide whether an early and a late lift should both remain visible.'),
('The Collapse across shows','Review the 16 matches and eight wins. Naruto S1 and Goblin Slayer S2 look too permissive. Nabari’s late decline is a useful positive example, though it currently ranks third. Decide how a recovered finale should affect Log Horizon S1.'),
('In/Spectre S2','Consider giving Staircase priority over individual lifts when a complete three-level structure qualifies. Here it passes every edit but ranks fourth on the original scores.'),
('Dandadan S1','Consider an exclusivity check for distinct drops and whether repeated crashes should favor volatility. Define a separate crash carefully. Only the last drop passes the current sustained-collapse rules. Multiple nearby splits may describe one event.'),
('Spice and Wolf S2','Review both parts of the switch. Second Wind tolerates a four-episode dip. Twin Peaks rejects the last pair on both mean and surplus. Decide how long an improvement must hold and how to treat a short returning peak.'),
('Akashic Records S1','Review whether two low final episodes should earn full persistence and beat the longer decline. Compare with Hajime no Ippo, which also ends with two lows.')]
method=[
('What was compared','The original repository and the same Draft 1 simulation used in the earlier review. 39 eligible installments, 27 titles, 636 scores. Each season or movie is independent. All eligible installments have the listed number of scores. A01–A21 are shown. A22 Flatline was checked for continuity and has zero draft matches. The old Flatline result remains visible.'),
('What strength means','Old strengths are the raw values used by the repository, including its 0.55 admission threshold. Draft points start at the pattern’s floor only after every requirement passes. They rank matches and do not represent probabilities. The old and new scales are separate. Only the highest-scoring instance of each name enters the ranking. Exact ties favor more supporting episodes, then lower ID.'),
('How to read the evidence','The opening and ending each take one quarter of the scores rounded to the nearest whole number, halves up, with a minimum of two. The middle contains the remaining scores. Correlation ranges from −1 for a straight decline to +1 for a straight rise. Population spread is the square root of the mean squared distance from the average.'),
('What a break means','“After E06” puts E06 in the first group. Both sides need at least two scores. A supporter on the high side reaches the lower average plus 0.50. A supporter on the low side is at or below the higher average minus 0.50. Fit measures the share of total squared variation removed by replacing one overall mean with two group means.'),
('Interpretations retained','Use exact thirds. For gradual breaks, the immediate and recent-median moves must agree with the direction or be zero. A late A08 blocks A09 for that ending. Test all same-direction splits for a plateau. Divide the tail into halves with the odd extra score in the second. Reject when their means differ by less than 0.25 and the split beats a line by ≥10 percentage points.'),
('Peaks and volatility','Streaks use a strict floor. Neighbors need a valley at least 1 below the weaker mean. Higher surplus takes priority. A competitive third peak can trigger Mountain Range. Heart Monitor uses transitions between retained moves as the denominator. Small skipped moves count toward elapsed time in the next leg.'),
('Limits of the edit check','The 1,234 single-score edits are a sensitivity check, not a quality grade. The original value is restored after every test. “Kept” allows the best split to move. A pattern can be robust and still describe a show poorly. The 11 shorter installments listed below all have fewer than six scores.')]
excluded='  ·  '.join(f'{s["id"]} ({s["n"]})' for s in json.load(open('old.json')) if s['n']<6)
