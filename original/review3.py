from comments import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import lxml.html as html, re,fitz
for fontname,file in [('La','artifacts/lato/Lato_400Regular'),('LaB','artifacts/lato/Lato_700Bold'),('DV','dejavu/DejaVuSans')]:fm.registerFont(TTFont(fontname,'/usr/share/fonts/truetype/'+file+'.ttf'))
fm.registerFontFamily('La',normal='La',bold='LaB',italic='La',boldItalic='LaB')
W,H=A4;X=36;w=W-X*2
c=Canvas('Fingerprint-Review-2.pdf',pagesize=A4)
c.setTitle('Episode fingerprints | Review 2 · What changes by show');c.setAuthor('Anime review analysis')
ink='#152f40';teal='#066963';muted='#456072';navy='#163b51';line='#cddddd'
def rect(x,y,r,h,color):
 if draw:c.setFillColor(HexColor(color));c.rect(x,H-y-h,r,h,fill=1,stroke=0)
def txt(x,y,t,size,color=ink,bold=False,end=False):
 if not draw:return
 c.setFont('LaB' if bold else 'La',size);c.setFillColor(HexColor(color));(c.drawRightString if end else c.drawString)(x,H-y,t)
def para(s,x,y,r,size=10.6,bold=False,color=ink,lh=1.31,align=0,measure=False):
 p=Paragraph(('<b>'+s+'</b>' if bold else s),ParagraphStyle('p',fontName='La',fontSize=size,leading=size*lh,textColor=HexColor(color),alignment=align))
 h=p.wrap(r,2000)[1]
 if draw and not measure:p.drawOn(c,x,H-y-h)
 return h
draw=False
def safe(s):return re.sub('[⅔→₀↑]',lambda m:'<font name="DV">'+m[0]+'</font>',escape(s))
def link(key,x,y,ww,h):
 if draw:c.linkRect('',key,(x,H-y-h,x+ww,H-y),relative=0,thickness=0)
def linepara(s,fs=10.2,b=False,col=ink,gap=5,lh=1.23):
 global y
 y+=para(safe(s),X,y,w,fs*f,b,col,lh)+gap*f
def box(s):
 global y
 h=para(safe(s),X+9,y+5,w-18,10.4*f,False,ink,1.25,measure=True)
 rect(X,y,w,h+12,'#fff3e7');rect(X,y,2.6,h+12,'#bf612e')
 para(safe(s),X+9,y+5,w-18,10.4*f,False,ink,1.25)
 y+=h+19
def grid(head,lines,widths,fs=9.2,pad=3,rank=False):
 global y
 for j,row in enumerate([head]+lines):
  args=[];x=X
  for m,(label,width) in enumerate(zip(row,widths)):
   size=fs if j else min(fs,9)
   args.append((safe(label),x+3,y,w*width/100-6,size*f,not j or m==0 or (rank and j==1) or label=="Yes",'#ffffff' if not j else (teal if rank and j==1 else ink),1.16))
   x+=w*width/100
  hs=[para(*v,measure=True) for v in args];h=max(hs)+pad*2*f
  rect(X,y,w,h,navy if j==0 else '#d9f0ea' if (rank and j==1) or (j and row[1] in ['Yes','Title yes']) else '#f0f5f5' if j%2==0 else '#ffffff')
  for a,ht in zip(args,hs):para(*a[:2],y+(h-ht)/2,*a[3:])
  y+=h;rect(X,y-.3,w,.3,line)
 y+=5*f
def plot(s):
 global y
 x=s['scores'];k=s['k'];n=len(x);hh=70*f
 if draw:
  Xp=lambda i:X+18+(w-27)*i/(n-1);Y=lambda v:H-y-5-(10-v)*hh/10
  for val in [2,4,6,8,10]:
   txt(X,y+8+(10-val)*hh/10,str(val),8,muted);rect(X+13,y+5+(10-val)*hh/10,w-13,.45,line)
  c.saveState();c.setStrokeColor(HexColor('#c36233'));c.setDash([4,2]);c.setLineWidth(1.25)
  for l,r in [(0,k),(k,n-k),(n-k,n)]:
   m=mean(x[l:r]);c.line(Xp(l)-4,Y(m),Xp(r-1)+4,Y(m))
  c.setDash([]);c.setStrokeColor(HexColor(teal));c.setLineWidth(1.5)
  for j,v in enumerate(x):
   if j:c.line(Xp(j-1),Y(x[j-1]),Xp(j),Y(v))
   c.setFillColor(HexColor(navy));c.circle(Xp(j),Y(v),1.95,fill=1,stroke=0)
   if n<30 or (j%3==0 and j<n-2) or j==n-1:
    c.setFillColor(HexColor(muted));c.setFont('La',8);c.drawCentredString(Xp(j),H-y-hh-8,str(j+1))
  c.restoreState()
 y+=hh+13
from completeweb import chart,table
rob=json.load(open('rob2.json'))
pages=[]
def page(key,title,category='Review notes'):
 global items
 items=[];pages.append((key,title,category,items))
def p(s):items.append(('p',s))
def h(s):items.append(('h',s))
def tip(s):items.append(('note',s))
def todo(s):items.append(('todo',s))
def tab(cols,rows,widths):items.append(('t',(cols,rows,widths)))
def graph(i):items.append(('g',i))
def small(s):items.append(('small',s))
def concat(a):return ', '.join(sorted(a)) or '—'
def label(i,t,old=False):
 if not t:return head(i,t)
 q=next(iter(t.values()))
 return (q['name'] if old else head(i,t))+' '+grade(q)
def place(q):
 if q.get('reg'):return q['reg']
 if q.get('b'):return 'After '+ep(q['b'])
 return span(q)
def compare(i):
 old=original(i);new=trial(i)
 return [short(i),label(i,old,True),label(i,trial(i,False)),label(i,new),verdict(i)]
def changes(i):
 old=original(i);new=trial(i)
 return [short(i),concat(new.keys()-old.keys()),concat(old.keys()-new.keys()),concat(newtraits(i)-before(i)),concat(before(i)-newtraits(i))]
def arr(i):return head(i,original(i))!=head(i,trial(i))
page('overview','Which fingerprints change?','Review 02   /   Preliminary simulation')
tip('28 of 39 installments change a match, a winner or a secondary trait. That covers 18 of 27 titles. The biggest unresolved cases are Naruto S2–S3, Spice and Wolf S2, Next Senki and Log Horizon S1.')
p('I compared the previous by-show draft with two simulations on the same 636 scores. The first applies the structural changes. The second also tests provisional weights, persistence and priority. Neither changes the repository.')
tab(['What changes from Draft 1','Structure','Full trial','What counts'],[['Winning rule or fallback','9','15','A different rule leads, even if its name stays the same.'],['List of qualifying primaries','18','20','A match appears or disappears at any rank.'],['Secondary traits','19','19','A badge appears or disappears.'],['Any of the above','25','28','Each installment counts once.']],[30,13,12,45])
h('All 15 changes of winning rule')
tab(['Installment','Draft 1','Structure','Full trial','Goal?'],[compare(i) for i in order if arr(i)],[23,23,22,24,8])
small(guide)
h('When the name and the rule disagree')
p('Haruhi S2 and Next Senki still say Shooting Star, now because of the broad middle test. Healing Magic S1 and The Vampire Dies S1 keep their winning rule under a new name. Thirteen installments change both the rule and the displayed name.')
p('I aligned the old Shooting Star with Singular Peak, Twin Peaks with Double Peak and Mountain Range with the corresponding higher count. Simple renames and changes in points alone are excluded from the totals.')
small('30 December 2026   /   Source snapshot ef13484   /   The show pages include every passing match and all retained traits. The last pages are the pre-commit checklist.')
for j in range(2):
 page('changes'+str(j+1),'Every gain and loss  /  '+str(j+1),'Full trial   /   By installment')
 p('A primary match can disappear without changing the headline. A dash means no change in that column. Use the first table for winner changes, including those caused only by points or priority.')
 tab(['Installment','Primary added','Primary lost','Trait added','Trait lost'],[changes(i) for i in ids(anychange)[j*14:(j+1)*14]],[21,19,19,23,18])
 if j==0:
  h('How to count the changes')
  p('Primary matches rise from 81 to 86 through 17 gains and 12 losses. The 20 installments with different matches and the 15 with different winners overlap in 12 cases. That makes 23 affected by a primary change, across 15 titles.')
  p('BlueLock S1 gains three traits at once. Goblin Slayer S2 loses Death Throes as a trait and gains it as an archetype. The old combined Goblin Slayer sequel label is separate from all installment totals.')
 else:
  h('The 11 eligible installments outside the change list')
  p(listi(ids(lambda i:not anychange(i)))+'.')
  p('Strength and display names can still change. The 20 match-list changes span 13 titles. The 15 winner changes span 12 titles and the 19 trait changes span 13. Separately, 11 short installments stay Too Early to Call under the existing six-score rule.')
  p('Secondary assignments rise from 55 to 74 through 24 gains and five removals. The old combined title badge disappears. The trial gives a sequel badge to four individual installments.')
page('haruhi','Haruhi Suzumiya  /  Why both got 15')
tip('The old exclusivity score asks “Is there another qualifying streak?” S1 has several nearby highs, but none lasts long enough to count. S2 genuinely stands alone. The formula gives the same answer to both.')
h('Season 1    /    The old peak is E03–06')
graph(29)
p('The four scores are 7.75, 6.50, 9 and 7.75. Their total of 31 divided by four is 7.75. The middle of the sorted season scores is 6.25. Subtract that floor four times from 31 and the surplus is 6. E01, E08 and E13 reach 7.25, 7.25 and 7.00 but stand alone.')
h('Season 2    /    The old peak is E06–10')
graph(30)
p('The five scores are 6.50, 7.25, 7.75, 8.50 and 7.75. They total 37.75, averaging 7.55. Subtract five times the 5.75 floor for a surplus of 9. The highest outside score is only 6.25, a full 1.30 below the streak average.')
small('On all charts, teal joins the scores in order. Orange dashes show the opening, middle and ending averages. Each edge uses a quarter of the scores rounded to the nearest episode, with halves rounded up.')
tab(['Draft 1 component','How to get the number','S1 value / points','S2 value / points'],[['Starting points','Pass all tests first.','45','45'],['Height','Streak average minus season average.','7.75 − 6.304 = 1.446 / +5.97','7.55 − 6.107 = 1.443 / +5.94'],['Edge contrast','Subtract the higher of opening and ending.','7.75 − 6.875 = 0.875 / +1.45','7.55 − 5.50 = 2.05 / +7.63'],['Exclusivity','No other independent streak survived.','1 / +15.00','1 / +15.00'],['Outside stability','Spread of all remaining scores. Lower is better.','1.262 / +3.90','0.550 / +9.60'],['Old Shooting Star','Add the unrounded points.','71.32','83.17']],[21,35,22,22])
p('Almost the entire 11.85-point gap comes from contrast and stability. Height barely differs because S1 also has the higher overall average. Surplus helps find the streak. It earns no extra points on its own.')
page('haruhi2','Haruhi  /  The decline and the new test')
h('How a measurement turns into points')
p('Height earns up to 15 points. At a lead of 0.75 it gets zero, and at 2.50 it gets all 15. S1 is 0.696 above the starting line out of a possible 1.75. That is 39.8% of the way, so it gets 39.8% of 15, or 5.97. Bigger values stop earning points at the limit.')
p('Contrast gets 10 points between 0.60 and 2.50. Stability gets 10 as outside spread falls from 1.75 to 0.50. Spread means how far the scores typically sit from their average, with large misses counting more. Exclusivity adds 15 whenever only one streak survives. That makes it effectively a fixed bonus.')
h('The old opening includes part of the S1 peak')
p('Opening and ending use four episodes each. In S1 those averages are 6.875 and 5.125. E03 and E04 are in the opening and in the peak. S2’s corresponding averages are 5.50 and 5.188, entirely outside the peak. The new comparison keeps the chosen block out of both sides.')
tab(['Best five-episode window','Before','Inside','After','Lead over stronger side'],[['S1   E04–08','7.000','7.300','5.125','0.300   /   misses'],['S2   E06–10','5.400','7.550','5.188','2.150   /   passes']],[34,13,13,13,27])
p('Five episodes cover at least 33% of 14. Three episodes at each edge are protected. In S1 the low ending drags the pooled outside average to 5.75. That makes a 1.55 lead look convincing even though the opening is only 0.30 behind. I used a 0.75 lead over each side as a trial setting.')
p('S2 earns 45 base points, 20 for the 2.15 lead, 15 because all five scores beat 5.40, and 9.60 for the quiet outside scores. Total 89.60. Its Singular Peak keeps 83.17. S1’s Singular Peak falls to 56.32 after the outside-high penalty.')
h('S1 does fall hard. Why does Heart Monitor win?')
p('From E08 to E12 it goes 7.25, 4.50, 5.75, 5.50, 3.00. Then E13 jumps back to 7.00. The last six average 5.125 against 7.188 through E08. That supports The Collapse at 79.30. Across the whole season, 12 of 13 moves are large and 10 of 11 opportunities reverse direction. Heart Monitor scores 81.98 in Draft 1 and 84.76 in the trial.')
p('Long Goodbye wants some decline in both halves. Opening to middle loses only 0.167 of the total 1.75, or 9.52%. It needs 15%, or 0.263. The late fall is real. It is concentrated too late for this rule.')
tip('Late Fade now qualifies at 64.86 after E10. Removing the competing late Collapse split after E11 frees it. Relaxing the 0.50 tolerance alone has no effect here.')
page('naruto','Naruto  /  What Heart Monitor rewards')
p('Spread describes how scattered the scores are. Average absolute move describes how far you travel from one episode to the next, ignoring direction. A run of 4, 4, 8, 8 and one of 4, 8, 4, 8 have the same spread. Their average moves are 1.33 and 4.00.')
tab(['Draft 1 input','How it works','S1','S2'],[['Spread','Distance around the season average. No direct points.','1.854','1.893'],['Average move','Add all step sizes and divide by the number of steps. Must exceed 1.14.','1.647','1.809'],['Turn frequency','Keep moves of 0.75 or more. Count how often the next kept move reverses direction.','16/24 = 66.7%   +4.28','21/33 = 63.6%   +3.17'],['Severity','At each turn, take the smaller of the two swings, capped at 3. Average those values.','1.984   +10.56','2.774   +17.31'],['Speed','A two-step leg gets half the speed credit of a one-step leg. Use the longer side of each turn.','0.563   +4.64','0.440   +3.63'],['Coverage','Fraction of all steps large enough to keep.','25/34   +8.09','34/47   +7.96'],['Total','Start at 45. Add the last four bonuses.','72.57','77.07']],[20,47,16.5,16.5])
p('A leg joins kept moves in the same direction. Skipped steps still take time. A turn rate of 55% just gets through the door. Only the distance from 55% to 100% earns the 16.5 frequency points. S2 covers 19.2% of that distance. Its high severity earns most of its bonus.')
h('S1    /    Two episodes out of 35')
p('The old Second Wind uses 4.75 before the break and 7.508 after it. E02→03 jumps 2.75. That earns 82.05 despite covering only 5.7% before the lift. A 14% minimum pushes the best break to E05 at 66.96. At 20% or 25% it moves to E11 at 66.00. The extra persistence test removes it.')
p('The old 93.03 Twin Peaks used E12–19 and E27–29. The 12% floor requires five episodes. E23–29 averages 8.393, above the 8.10 target, but E26 at 6.50 breaks the streak. A one-dip bridge could join them. It is a separate decision. The old Collapse after E29 also repeats earlier lows such as E01–02. Heart Monitor now wins at 74.51.')
h('S2    /    Why 1.9 did not guarantee a win')
p('1.893 is spread. The 1.14 test uses 1.809. Both look large, but the old test gives no extra points above 1.14. Second Wind’s E09 break lifted 5.556 to 8.051 with a 4.25 jump and support from 8/9 and 33/39 scores. Its 81.31 beat 77.07.')
tip('The new weighting raises Heart Monitor to 81.34. Sawtooth finds five cycles and scores 84.83. Only four of 88 single-score edits switch the win to Heart Monitor. The new competitor explains the remaining mismatch.')
page('abyss','Takt op.Destiny and Naruto S3  /  The low middle')
h('Takt op.Destiny    /    A deep and unusually broad dip')
graph(13)
p('Average E01–03 for the opening, E04–09 for the middle and E10–12 for the ending. The results are 7.750, 6.042 and 7.583. The rule compares the middle to the lower end so that one great edge cannot carry the whole result.')
tab(['Part','Calculation in Draft 1','Points'],[['Base','Both edges clear the middle by 0.75. At least two middle scores are low. Neither The Phoenix nor The Landmine takes priority.','45.00'],['Depth','7.583 − 6.042 = 1.542 using unrounded means. That is 35.2% of the distance from 0.75 to 3.00. Multiply by 22.5.','7.92'],['Balance','The edges differ by 0.167. Equal edges earn 12.5. A difference of 2 earns zero. This keeps 91.7%.','11.46'],['Breadth','7.583 − 0.75 = 6.833. The scores 4, 5, 6.50, 6.75 and 6.75 are all below that line. Only 7.25 is above. Five sixths of 15.','12.50'],['Total','Heart Monitor scored 74.14. Twin Peaks scored 73.72.','76.875']],[17,69,14])
p('Heart Monitor has four turns in seven opportunities, just above its 55% minimum. That earns only 0.79 of 16.5 frequency points. Twin Peaks uses E01–02 and E09–10 while leaving out the 10 finale. The low middle is a better description of most episodes.')
p('The trial raises Abyss to 83.208 by moving full depth credit to 2.00. But 10 beats the earlier average of 6.568 by 3.432. Final Boss gets 50 + 30.724 for that lift + 2.50 for beating 9.25, or 83.224. The unrounded margin is about 0.015. Twelve of 23 small edits give the win back to Abyss.')
h('Naruto S3    /    A shallower dip across a longer run')
graph(5)
p('The three averages are 8.375, 7.227 and 8.500. Depth is 1.148. Just 11 of 22 middle scores are at or below 7.625. That earns 7.50 breadth points against Takt’s 12.50. Its very similar edges help, but the new depth scale only lifts 68.20 to 71.38.')
tip('Sawtooth wins at 72.55. The four cycles cover 17 of 41 positions after merging pauses. Awarding full depth credit at 1.75 instead of 2.00 would give Abyss about 73.17. Test that separately before adopting it.')
page('lifts','What kind of improvement is it?')
tab(['Pattern','Question it answers','How to tell'],[['Gentle Rise','Is there a small overall rise?','Opening to ending gains 0.75–1.33. The middle must sit between them.'],['Slow Burn','Does improvement accumulate across the run?','Same test, total gain over 1.33. Each part delivers ≥15% of it. Both rises need a trend correlation of at least 0.45 and must avoid the plateau veto.'],['Second Wind','Is there a clear step up?','Before two thirds, later mean rises ≥1. First new score beats the previous by ≥0.75 and recent median by ≥0.50. Ending stays ≥0.50 above the earlier average.'],['Late Bloomer','Does the lift come at the end?','Break at or after two thirds. Later mean rises ≥1. Ending beats opening and middle by ≥0.75. No sudden jump required.'],['Staircase','Are there two or more durable lifts?','At least three stable levels and a gain ≥1.25 at every step. Whole sequence must fit the levels well.'],['Clutch Finisher','Do arcs repeatedly end well?','A secondary trait. At least three recorded arcs. In at least two thirds, the last score beats that arc’s earlier average by ≥0.75.'],['Final Boss','Is the last episode exceptional?','Only the finale matters. The trial requires a lead over the previous average above 1.55. Beating the record adds points.']],[22,32,46])
h('In/Spectre S2    /    Why consistency alone falls short')
graph(8)
p('Its actual levels are 4.125 for E01–02, 6.417 for E03–08 and 8.063 for E09–12. They rise by 2.292 and 1.646. The three levels explain 93.2% of variation against 79.9% for the simpler fit. That removes 66.1% of what the simpler fit missed.')
p('Staircase starts at 55. Fit adds 10.41. The smaller step earns just 4.27 of 13.50. Spread within the least stable level adds 5.27. Consistency is the ratio 1.646 / 2.292 = 71.8%, adding 3.23 of 4.50. Total 78.19.')
p('Doubling consistency to 20% while shrinking the other weights proportionally gives 79.20. That still loses to the old Second Wind at 85.99 and Late Bloomer at 79.78. Giving a qualified Staircase priority over the single rises solves the exact conflict without inflating its points.')
h('Is there room for a weak opening?')
p('Yes, as a trait. A trial screen with E01–03 below 6 on average, a later mean at least 1 higher and 75% of later scores at least 0.50 higher finds In/Spectre S2, Naruto S1 and Vinland S2. Their whole-season shapes differ. This screen is excluded from the counts.')
page('sakamoto','Sakamoto and Dandadan  /  What the tests mean')
h('Sakamoto    /    “Flat” describes two averages')
graph(17)
p('The first six average 7.75 and the last six average 5.333. Now divide that last group in half. E07–09 are 7, 5.5 and 3.5. E10–12 are 6.25, 4.75 and 5. Both triples add to 16. Their averages are identical even though the individual scores jump around.')
p('Imagine predicting each episode. Subtract the prediction from its score, square that miss so positive and negative errors cannot cancel, then add all the squared misses. Smaller totals mean closer predictions.')
tab(['Prediction','Total squared misses','Share of error removed'],[['Use the same average for every episode','27.729','0%   /   starting point'],['Use one steadily declining line','13.092','1 − 13.092 / 27.729 = 52.8%'],['Use 7.75 then 5.333 after E06','10.208','1 − 10.208 / 27.729 = 63.2%']],[42,22,36])
p('The two-level model gains 10.4 percentage points. It clears the 10-point cutoff and both tail averages differ by less than 0.25. That blocks Long Goodbye. The separate Collapse test can choose a different break. I would call this “similar late averages” because “flat” suggests much calmer scores.')
h('Dandadan    /    The rolling average includes the 10')
tab(['Drop','Mean through high','Protection threshold','Counts?'],[['E04→05   8.50 to 5.75','Not needed','Only drops from 10 get protection.','Yes'],['E07→08   10 to 8.00','53.5 / 7 = 7.643','7.643 − 0.50 = 7.143','No, 8 is higher'],['E09→10   10 to 4.25','71.5 / 9 = 7.944','7.944 − 0.50 = 7.444','Yes']],[30,22,30,18])
p('All three starts clear the usual 8.292 requirement and fall at least 1.50. Two events remain, enough for Post-climax Hangover. The trial also removes events starting at Cyberpunk E06, Naruto S2 E11, 15, 26 and 47, and Naruto S3 E27 and 44. No installment changes this badge.')
h('Why Big Swings asks for fewer turns')
p('It tries to catch big moves that continue in one direction. For example, 4, 6, 8, 10 has large moves with zero reversals. Dandadan averages 2.068 per move and keeps ten of 11 moves. Eight of nine direction comparisons turn around, or 88.9%. That fits Heart Monitor. Big Swings requires less than 50%.')
tip('Zero of 39 qualify for Big Swings. If the intended meaning is simply large jumps, remove the reversal test and allow overlap. If it means long runs in one direction, keep the test and rename it. I left it unchanged. Removing the cap adds Dandadan, Erased, Goblin Slayer S2, Haruhi S1, Naruto S1 and S2, Takt and Vinland S2.')
page('peaks','How many peaks should count?')
h('One family for local highs, one test for a broad middle')
p('Singular Peak inherits the old Shooting Star. Double Peak inherits Twin Peaks. Three or more qualifying peaks use the old Mountain Range score, with the name set by the count. A new Shooting Star can coexist with a local peak because it asks whether a whole central stretch beats both sides.')
tab(['From Draft 1 to full trial','Before','After','Reason'],[['Singular Peak','8','8','Naruto S1 gains one, Log Horizon S1 loses one.'],['Double Peak','11','8','Nabari, Log Horizon S2 and Naruto S1 lose it.'],['Triple Peak','2','0','Naruto S2 and S3 lose short peaks. No higher counts.'],['New Shooting Star','—','9','Four lead. See all nine below.']],[31,12,12,45])
h('New Shooting Star    /    All nine matches')
tab(['Installment','Block','Left mean','Inside','Right mean','Lead','Points'],[[short(i),q['reg'],F(q['u']),F(q['m']),F(q['v']),F(q['gap']),grade(q)] for i in order for q in [trial(i).get('Shooting Star')] if q],[27,16,12,10,13,10,12])
p('The lead subtracts the stronger side. BlueLock, Nabari and Vinland S2 qualify by less than 0.04 above the 0.75 cutoff. Erased gets a win with only two of four inside episodes above the stronger side. An average can hide a divided block.')
h('Your 9, 9, 9 / four 2s / 9, 9, 9 / 2, 8, 2 example')
p('The 8 is exactly one point below the two 9 averages. It is surrounded by 2s, so it is a real rival even though a single episode cannot be a counted peak. The old Double scores 99.52. Subtracting 15 leaves 84.52, still above False Dawn at 82.04. A soft penalty alone does not guarantee rejection.')
tip('I would separate “weakens the score” from “blocks Double”. Give an isolated rival bounded by deep lows a veto if it must disqualify the pair. Keep a smaller penalty for a nearby shoulder. The trial uses a single broad penalty and shows which results need that distinction.')
p('For very long runs there is a mathematical consequence. With a 12% minimum for each peak and at least one separating score, even eight peaks require a very long series. Both old Triple matches disappear in this dataset.')
cases={
27:'Accepted as a good Collapse. Through E10 the mean is 6.125, then 4 and 3.5 average 3.75. Both stay low. The middle trails the opening by 0.917. Raising Late Fade’s allowance to 1.00 clears that test, but a qualifying late Collapse still takes precedence.',
15:'E01–03 and E05–09 cover 8/13, or 61.5%. The old 84.55 Double nearly tied Collapse. The width penalty costs 10 and E12 at 8.25 costs 15 more. All four scores after E09 support the fall. Collapse now leads comfortably.',
19:'The peaks average 9.00 and 8.958. Outside them, E01 at 9.50 and E08 at 8.50 both challenge the weaker one, as do E19 and E22. The 15-point deduction matters. At 10 instead, Double wins again.',
20:'E06→07 jumps from 3.5 to 10. The last eight average 9.219 versus 5.625 before. The last part supplies 63.9% of the overall rise, adding 2.78 to Slow Burn. A finale can now qualify without setting a record.',
6:'Keep the removal of Slow Burn. E01–03 average 7.75 and the next seven average 9.00. Four of ten episodes reach 9. E06→07 lands at 8.25, above the protected cutoff of 8.00.',
23:'E04→05 drops 2.75 and E07 is already 10. The separate E09→10 crash is 5.75. The first recovery costs Collapse 15, moving it below Heart Monitor. See the rolling-average calculation in the Sakamoto and Dandadan notes.',
0:'E03 and E06 are both 9, but E04–05 are 6.23. Those two high scores pull a four-episode average above both sides. I would test a majority-above-both-sides requirement before accepting this Shooting Star.',
21:'I would keep Abyss. E01–03, E06–08 and E10–12 look like three hills, but average 10, 8.833 and 9.333. Only the first reaches 9.542. Together they occupy 75% of the run. This looks like a high baseline interrupted by dips.',
22:'E04–05 are both 5.50, a point above E08’s 4.50 but already below the proposed tail mean of 5.95. E09 returns to 7.50. Both candidate collapses fail. The last three drops shrink from 4 to 2.25 to 1.50, giving Death Throes.',
34:'A useful control for Akashic. Two final 4s sustain the fall after E11. The stronger peak rules reduce the runner-up peak score without displacing Collapse.',
29:'The dramatic slide arrives late and contains rebounds. E13 recovers from 3 to 7. Heart Monitor wins on the whole run. The E11 split fails persistence, allowing Late Fade to coexist with the earlier E08 Collapse. See the two Haruhi pages.',
30:'E06–10 beats both sides by at least 2.15. All five scores beat the stronger side average. The label stays Shooting Star but its reason changes. The old streak also survives independently as Singular Peak.',
31:'The E05 score of 6 is followed by 8 and 7.5. Broadening Landmine beyond the length change would add it as a weaker alternative here. That collateral match is worth checking before loosening the rule for Log Horizon.',
18:'The two groups remain distinct. The later low tail repeats earlier lows around E04–05, so Collapse drops out. The leading rule keeps its score under the new Double Peak name.',
16:'No qualifying pattern in either pass. A mean of 6.667 puts it in Simply average. The high at E07 is a single episode.',
7:'E05 and E08 equal the 6.75 floor, so the old strict test cuts them off. E06–07 average 7.625. Both neighbors and E12 are within one point. E05–08 would average 7.188, enough for the 7.063 target. A 5.50 finale would sit 1.25 below those shoulders. Neither the scores nor boundaries were changed.',
8:'Two lifts lead to three stable levels. The 20% minimum removes the E02 Second Wind instance. Late Bloomer would win on raw points. The tested priority gives Staircase the headline and keeps the other scores visible.',
35:'E13–14 is only 2/25 and now needs three. After E21 the average falls from 5.810 to 3.813. Three of four stay low but the finale returns to 6. A two-episode Landmine still fails because the rest has spread 0.811 and E24 is 1.50 below its median. I would flag the recovery.',
36:'The E22–23 pair is shorter than the new three-episode minimum. The remaining peak starts at the edge and cannot qualify alone. With a 4.35 mean the result is Simply bad. The earlier installment averaged 5.49.',
9:'No qualifying pattern. The average is 6.854. Requiring only a positive advantage over each side, however small, would make this a Shooting Star.',
10:'Gentle describes the net gain of 1.083 across the three windows. It ignores the sudden 6 to 9 jump at E07. I would hide the weaker Gentle Rise when a strong step explains the same gain. Slow Burn stays absent.',
12:'Simply good follows from the 8.135 mean even though just 8 of 13 reach 8. The earlier 80% restriction remains removed.',
28:'Each old peak lasted two episodes. A 26-episode run now needs four. The trial also punishes the recovered fall at E02→03, far from the E20 collapse you liked. That drives Collapse to its 50 floor. I would limit the rival-drop search to a more recent window.',
3:'The E02 Wind, the short second peak and both late Collapse candidates drop out. The E12–19 block survives as a single peak. The newer broad test starts at E08. The two compressed climbs cover 8/28 positions, short of one third.',
4:'Five climbs cover 21/39 compressed positions. E37–44 merges E38–40 and E41–42. The climb from 6.75 to 10 then falls to 5. A long pause still counts as one position. Heart Monitor clears every entry test and finishes second.',
5:'Four qualifying climb-and-crash cycles beat Abyss by 1.17. Breadth is the limitation. Only half the middle scores sit at least 0.75 below the weaker edge. The 12% minimum also removes the old three short peaks.',
11:'The protected edges exclude E09–11 from the new Star. E07–10 still averages 8 versus 7.042 and 7.125. E11 is itself 8. The window moved left and still won. E04 at 6 is only 0.25 below the next low, too close for Landmine. A quiet ending test would help.',
37:'Movement of 1.396 earns little on the new scale, so the E04 lift edges ahead by just 0.08. Fourteen of 26 small edits return Heart Monitor. I would treat this as a near tie.',
38:'Yahari S2’s E02–04 average 8.50 against 8.938 for E06–09. Those early scores and E13 at 8 weaken Singular Peak. The protected middle-third test rejects it. Collapse remains first.',
17:'The late triples have the same average even though their scores fluctuate. That blocks Long Goodbye. The best Collapse break is after E08, separate from the E06 split used to block the trend. The premiere beats the rest by 1.591.',
24:'The 10 finale beats the earlier 7.958 mean by 2.042 but the earlier 9.25 record by only 0.75. The old record hurdle was 0.994. Removing it earns 50 + 8.03 for the lift + 2.50 for the record. Abyss still wins.',
25:'The old E02 Wind allowed E07–10 at 7.25, 6, 6 and 7. The strict peak begins at E03, since 7.75 beats 7.50. E11–12 average 8 against a required 8.083 and supply only 1 of 1.50 surplus. Even choosing E04–06 cannot fix the second peak. The new Star uses E03–06.',
26:'The six scores average 6.042 following S2’s 7.333. The 1.292 drop earns the sequel badge. There is no primary match.',
13:'Five of six middle episodes are low and the two ends are only 0.167 apart. A 10 finale now barely beats this shape on points. See the worked calculation with Naruto S3 before choosing a winner.',
14:'The example works as a rename. E06–07 average 7.50. E01 also reaches 7.50, so the trial gives less exclusivity credit. No broad middle block wins.',
32:'The E08 score of 3.50 is 2 below the remaining median and 1.25 below the next lowest. The rule wants 2.50 and 1.50 respectively. A looser test would make Landmine first. Simply average is the current fallback.',
1:'Two sequences compress to 7.82, 9, 10, 7.82. They span E01–05 and E16–22. That converts Simply good into Sawtooth. These repeated plateaus make a useful test of whether long pauses should be unlimited.',
2:'The average move is 2.304. E12 reaches 9 outside E08–10 and E21–23. E18 at 8 also challenges the weaker peak. Heart Monitor wins all 47 one-score edits. The E02 Second Wind disappears.',
33:'E07 is 8.75, but E06 equals the 6.25 floor and E08 is 4.75. A one-episode spike cannot clear the two-episode minimum. I would keep Simply average unless isolated spikes get their own trait.'}
assert set(cases)==set(order)
def showrows(i):
 o=original(i);t=trial(i)
 lines=[]
 for k in list(t)+[k for k in o if k not in t]:
  a=o.get(k);z=t.get(k)
  lines.append([k,grade(a) if a else '—',grade(z) if z else '—',place(z) if z else 'Lost   /   '+span(a)])
 if not t:lines.insert(0,[head(i,t),'—','—','Fallback at mean '+F(data[i]['M'])])
 return lines
def tagtext(i):
 a=before(i);b=newtraits(i)
 return '   ·   '.join(k+concat(t) for k,t in [('Added   ',b-a),('Lost   ',a-b),('Kept   ',b&a)] if t) or 'No individual traits in either pass.'
groups=[order[z:z+2] for z in range(0,len(order),2)]
page('goalindex','Did the full trial match your notes?','By show   /   Select a row to open the notes')
p(guide)
items.append(('idx',None))
for z,ix in enumerate(groups):
 page('group'+str(z),'Show notes   /   '+str(z+1).zfill(2),'By installment   /   Full trial')
 for i in ix:items.append(('s',i))
page('traits','Secondary traits  /  Who gets the new badges?','Trait review')
p('Each trait is independent and contributes zero points to the headline. I kept the general six-score eligibility rule. The three replacements have no minimum number of high episodes.')
tab(['Installment','9+ / all','10 / 9+','10 / all','New high-score traits'],[[short(i),str(sum(z>=9 for z in x))+'/'+str(len(x)),str(x.count(10))+'/'+str(sum(z>=9 for z in x)),str(x.count(10))+'/'+str(len(x)),concat(newtraits(i)&{'Your Eggcellence','Absolute Peak','10 or bust'})] for i in order for x in [data[i]['scores']] if newtraits(i)&{'Your Eggcellence','Absolute Peak','10 or bust'}],[27,13,13,13,34])
p('Your Eggcellence has three recipients. Absolute Peak replaces it on Goblin Slayer S1 and Vinland S1. Seven get 10 or bust. Dandadan demonstrates the denominator. Just two episodes reach 9, but both are 10, so it gets 100% on that test.')
h('What actually changes in the other checks')
tab(['Rule','Evidence for the changes'],[['Scene Merchant','BlueLock S1 E24 A, Erased E11 A+, Naruto S2 E23 A+ and Spice and Wolf S2 E01 A+ qualify under the wider grade range.'],['Pilot Merchant','Premiere vs. later average is 9.50 vs. 7.826 for BlueLock S1, 8.25 vs. 6.708 for Oregairu S1, and 8.00 vs. 6.409 for Sakamoto. The average was already tested. Removing the record requirement adds these three.'],['Bottle Specialist','Both BlueLock S1 arcs pass, with endings 2.05 and 1.813 below their earlier arc averages. The old rule required three arcs.'],['Sequel Syndrome','Later means drop by 1.140 in Log Horizon S2, 1.667 in Spice S2, 1.292 in Spice S3 and 2.544 in Vinland S2. The comparison uses the immediately preceding scored installment.'],['Death Throes','Goblin Slayer S2 moves from badge to primary candidate at 81.88. It loses to False Dawn at 91.42. No other run qualifies.']],[24,76])
tip('The predecessor matters. Goblin Slayer has a 7.50 movie between seasons and Spice has a 9.00 OVA. Skipping short predecessors swaps Spice S2 out for Goblin Slayer S2. Using a drop greater than 0.10 instead of at least 1.00 adds BlueLock S2, Goblin Slayer S2 and Haruhi S2.')
p('Without the global six-score rule, Perfect Blue would get Your Eggcellence at 1/3, which is just over 33.3%. The one-score Spice and Wolf OVA would get Absolute Peak. Those are outside the 39-run totals.')
page('fallback','Fallbacks and unchanged rules','Reference')
p('With no scores, display the empty state. F01 takes priority with 1–5 scores. At six or more, only use the following categories when no archetype qualifies. A mean of at least 8 is enough for F02, with no 80% test.')
tab(['Fallback','Draft 1','Full trial','Which installments in the trial'],[[f'F0{j}  '+fnames[j],str(sum(not original(i) and fb(data[i]['scores'],False)==j for i in order)),str(sum(not trial(i) and fb(data[i]['scores'],False)==j for i in order)),listi(ids(lambda i:not trial(i) and fb(data[i]['scores'],False)==j))] for j in (2,3,4)],[25,12,12,51])
p('F03 covers at least 5 but below 8. F04 covers below 5. Erased and Vinland Saga S1 gain primaries. Log Horizon S2 loses its last primary.')
h('All 11 F01 cases stay Too Early to Call')
p('   ·   '.join(s['id'].replace('Yahari Ore no Seishun Rabukome wa Machigatteiru','Oregairu')+' ('+str(s['n'])+')' for s in shorts))
h('Checks kept as written')
tab(['Trait','Meaning','Matches'],[[tn(j),body,str(sum(j in passed(i) for i in order))] for j,body in [(2,'Repeated strong arc endings. See the comparison of rises.'),(3,'The top tenth reaches 9, the bottom tenth is more than 1.30 below the mean and spread exceeds 1.'),(5,'Average move ≤0.73 and overall spread below 1.'),(6,'At least 80% of scores reach the personal cutoff, the upper quarter boundary of eligible peer averages.'),(7,'Removing the best scores within 0.50 of the maximum, up to about one eighth of the run, lowers the mean by ≥0.40.'),(8,'Official score exceeds the episode average by at least 1.'),(11,'Average move above 1.425 and reversal rate below 50%.'),(13,'At least three arcs. Spread of arc averages weighted by length beats 0.80 and 80% of the covered score spread.'),(16,'First third has average move ≥1.14 and ≥1.5 times the rest, at least two turns and four scores in each part.'),(17,'Same test for the last third of a completed run.')]],[29,60,11])
small('All A01–A21 and T01–T17 were included in the comparison. A22 Flatline has no matches. Draft rules and scores remain in place unless a change is specified. The HTML edition includes expandable Draft 1 calculations for every show.')
page('sensitivity','How much do the assumptions matter?','Sensitivity checks')
p('Change one choice at a time while keeping the rest of the full trial fixed. These results show how many conclusions depend on settings that were left open.')
tab(['Middle block requirement','Matches','Wins','All winner changes vs. draft'],[['Beats each side by ≥0.75   /   main trial','9','4','15'],['Beats each side by any positive amount','22','8','19'],['Beats the combined rest by ≥0.75','19','5','16'],['Beats the combined rest by any positive amount','32','10','21']],[48,14,11,27])
p('The literal pooled test with any positive lead adds winners on Mato Seihei no Slave, Nabari, Spice and Wolf S3, The Vampire Dies, Vatican and Wistoria. Its 32 matches out of 39 suggest that searching for the best third will often find a difference by chance.')
tab(['Alternative','What changes versus the full trial'],[['Outside high costs 10 instead of 15','BlueLock S1 returns to Double Peak.'],['Average move gets 25% or 50%','At 25% Oregairu S1 returns to Heart Monitor. At 50% Nabari switches to Shooting Star.'],['Second Wind minimum of 14% or 25%','With persistence active, neither changes the winning rule or match list. Without persistence, Naruto S1 and Vinland S2 regain Second Wind at 20%.'],['No Staircase priority','In/Spectre S2 goes to Late Bloomer.'],['Count original Sawtooth durations','Naruto S1 switches to Sawtooth. Counting merged positions prevents pauses from creating extra coverage.'],['Relax more than Landmine length','Allow rest spread 0.85, median gap 2, separation 1.25, neighbors within 1.50. Adds Haruhi Movie, Log Horizon S1 and Vatican. Only Vatican wins.'],['Undo Collapse changes','Dandadan, Nabari and Naruto S1 switch to Collapse. The two extreme cases argue for distinguishing a remote rival from a recent one.'],['Revert Late Fade limit to 0.50','No match or winner changes. Other requirements still block the cases that cross the tolerance.']],[34,66])
h('One episode at a time')
p('I changed each score by +0.25 and −0.25 where the result stays between 0 and 10. I restored the score after each run. The full trial changes its winner on 93 of 1,234 edits (7.5%). Draft 1 changed on 76 (6.2%). This measures sensitivity to small edits.')
tab(['Installment','Edits that flip the winner','Most common alternative'],[[short(i),str(rob[i]['flips'])+' / '+str(rob[i]['total']),max((v,k) for k,v in rob[i]['wins'].items() if k!=head(i,trial(i)))[1]] for i in [33,37,13,28]],[39,29,32])
page('option','Four narrower changes worth testing','Optional comparison   /   Outside the main forecast')
tip('I would try a limit on consecutive pauses first. It keeps all five Sawtooth examples intact, gives Naruto S2 to Heart Monitor and stops Vinland S1 from picking up Sawtooth.')
p('I reran all 39 installments with each change individually and then with all four together. These are additional suggestions. The main tables and the show notes use the original full trial.')
h('1    /    Reject a climb with two consecutive pauses')
p('Keep a tie or a rise through +0.25 as a pause. Two in a row inside the climb now invalidate that climb. Naruto S2 loses E37–44 but keeps four cycles. Sawtooth falls from 84.83 to 78.92. Vinland S1 loses the long plateau on its second climb. This variant rejects the whole paused climb instead of restarting it midway.')
h('2    /    Look back only half a season for a recovered crash')
p('Check for a competing recovered drop only during the half-season immediately before the proposed break, rounded up. In Nabari that covers 13 episodes before E21. It ignores the drop at E02→03. Dandadan still sees E04→05. Nabari now wins by only 0.41, so keep it on the review list.')
h('3    /    Give full Abyss depth credit at 1.75')
p('This rewards a low middle sooner. It switches Naruto S3 and Takt. Goblin Slayer S1 also rises to 78.33 and Spice and Wolf S1 to 66.12. Neither changes winner.')
h('4    /    Require a majority inside the Shooting Star block')
p('More than half the inside episodes must individually beat the better outside average. This removes only Erased. Next Senki still passes all four scores. Requiring the block mean to beat every outside score instead removes six matches, and Next Senki falls back to Singular Peak. That stronger condition still misses the desired outcome.')
tab(['All winner changes vs. full trial','Full trial','Four changes together'],[['Erased S1','Shooting Star 61.65','Simply average'],['Nabari no Ou S1','Heart Monitor 63.41','The Collapse 63.82'],['Naruto S2','Sawtooth 84.83','Heart Monitor 81.34'],['Naruto S3','Sawtooth 72.55','Midseason Abyss 73.17'],['Takt op.Destiny S1','Final Boss 83.22','Midseason Abyss 86.77'],['Vinland Saga S1','Sawtooth 76.78','Simply good']],[34,33,33])
p('Together these settings give 84 primary matches. Against Draft 1, 18 installments change their match list, 14 change winning rule and 19 change secondary traits. The same 28 installments change in at least one way.')
small('These settings were chosen after looking at these shows. Performance on unseen seasons remains untested.')
page('rules','Simulation settings  /  Structure','Method   /   Provisional choices')
p('Both simulations use these choices. The proposals specify the direction of change. The margins, point scales and rounding below fill in open details for a reproducible preview. For a scale from one value to another, give zero credit at the first, full at the second and proportional credit between them. Stop at either limit.')
h('X Peak')
p('A streak is a continuous stretch above the lower of 7.50 and the median, the middle sorted score. Require at least 12% of the run rounded up, with a two-episode floor. Its average must beat the overall average by at least 0.75. The sum of each score’s distance above the floor must reach 1.50.')
p('Start with the highest total surplus. The average between neighboring peaks must sit at least 1 below the lower peak average. A single surviving streak must be inside the run and beat both fixed edge averages by 0.60. Two cannot jointly touch both outer ends. An extra peak counts toward three or more if it reaches within 0.50 of the weaker top-two mean or higher and has at least half its surplus. Keep the former scoring scales.')
h('New Shooting Star')
p('Slide a block of exactly 33% of the run, rounded up. Leave at least 15% on each side, also rounded up. Compare its average separately with everything before and after. Require at least 0.75 over the better side. Keep the highest-scoring passing block.')
p('Start at 45. Add up to 25 for the lead from 0.75 to 2.50. Add 15 times the share of inside scores that beat the stronger side average. Add up to 10 as spread outside falls from 1.75 to 0.50. A positive lead alone and a pooled outside average are tested separately.')
h('Sawtooth')
p('A climb needs two or more moves of at least +0.75. A tie through +0.25 joins adjacent scores and adds no move. Other increases below +0.75 interrupt the climb, as do all declines. Count a cycle only after a crash of at least 1.25. Require at least two cycles covering one third of the compressed positions. Do not count shared endpoints twice.')
p('Start at 50. Add 17.5 times coverage, up to 10 for mean climb from 1 to 3, up to 12.5 for average crash from 1.25 to 3.50 and up to 10 as cycles per compressed position reach 0.25.')
tab(['Example climb','Result before testing for the following crash'],[['4, 4.75, 5.5','Pass. Two increases of 0.75.'],['4, 4.75, 4.75, 5.5','Pass. The tie collapses.'],['4, 4.75, 5, 5.75','Pass. The quarter-point pause adds no step.'],['4, 4.75, 5','Fail. Only one real increase.'],['4, 4.75, 4.5, 5.75','Fail. A negative move breaks the climb.']],[39,61])
page('weights','Simulation settings  /  Scores and priority','Method   /   Provisional choices')
h('Included in both simulations')
p('Second Wind starts no earlier than 20% through the run, rounded up. The Landmine can cover one consecutive interior block of up to 10%, rounded down with a minimum of one. Its highest score must sit at least 2.50 below the remaining median and 1.50 below the remaining minimum. Remaining spread must be ≤0.75 and both neighbors within 1 of the median.')
p('Final Boss needs a finale more than 1.55 above the prior mean. Start at 50 and add up to 40 for a lead from 1.55 to 4, then up to 10 for beating the previous best by 0 to 3. There is no record requirement.')
p('Death Throes uses three successive drops of at least 0.75, the third low in the last third. Highs fall, lows rise, drops shrink and the third drop is at most half the first. The final high-low midpoint trails the opening by at least 1. Start at 50. Add up to 15 each for the first fall from 0.75 to 4, shrinkage from 50% to 100% and midpoint deficit from 1 to 3.')
h('Additional settings in the full trial')
tab(['Item','Tested choice'],[['Peak exclusivity','Subtract 15 once if any outside score reaches the weakest selected peak mean minus 1 or higher. This includes neighbors. Subtract 10 more if all selected peaks together cover over half the run. Keep each original point floor.'],['The Collapse','Reject a split if any earlier pair is at or below the later mean on both episodes, or the second new score rebounds above the earlier mean minus 0.50. Deduct 15, down to 50, if an earlier fall ≥2.50 recovers to within 0.50 of its start or higher in the next three episodes before this break.'],['Second Wind','Reject a split if two consecutive later scores are both below the earlier average plus 0.50. Search the remaining possible splits.'],['Slow Burn','Add up to 10 as the middle-to-ending rise contributes 50% to 100% of the total gain. Cap at 85. This is an approximation of timing.'],['Late Fade','Allow the middle to trail the opening by 1.00 instead of 0.50. Retain the competing late Collapse veto and other gates.'],['Staircase','When a simpler upward rule leads, set aside Gentle Rise, Slow Burn, Second Wind and Late Bloomer for headline selection if Staircase qualifies. Keep raw scores.'],['Midseason Abyss','Keep the minimum depth 0.75. Award all 22.5 depth points at 2.00 instead of 3.00.'],['Heart Monitor','Keep the admission tests and 45 starting points. Keep 60% of the old bonus and add up to 22 points as average move rises from 1.14 to 2.00.']],[26,74])
small('Source files   /   Fingerprint-Formula-Review(1).txt and Anime.txt from gitgudoizys/anime-review-claude22 at ef13484441c71456d2da1088b83249da187f99a3. The baseline is the previous by-show analysis with the agreed fallbacks. No source edits or commits.')
page('checklist','Pre-commit checklist  /  Archetypes','Review decisions   /   1 of 2')
p('Unchecked means awaiting review. “Trial” indicates an interpretation used to estimate the effect. An idea marked “open” has no effect on the main results.')
h('Local peaks and broad middles')
todo('Merge old Shooting Star, Twin Peaks and Mountain Range into Singular, Double, Triple, Quadruple and higher Peak labels. Keep a single count for the selected peaks.')
todo('Require 12% per peak. Decide how to handle uneven lengths and one-dip bridges. Recheck Naruto S1 E23–29, Nabari and the loss of both Triple matches.')
todo('Penalize total peak coverage over 50%. Angel Beats covers 8/13. Keep Collapse as the positive example there.')
todo('Reduce strength for outside highs within 1.0 of the peak level. Decide whether isolated highs between deep lows should veto Double. Test the 9s / 2s / 8 sequence, BlueLock, Vinland S2, Oregairu S2 and In/Spectre S1 including the wider E05–08 idea.')
todo('Create a separate Shooting Star over 33% of the run, excluding the outer 15% on each side. Choose the lead, averaging method and any inside majority requirement. Keep Haruhi S2 strong. Recheck S1, Erased, Next Senki, Log Horizon and The Vampire Dies.')
h('Rises, drops and endings')
todo('Require 14–25% before Second Wind and sustained improvement afterward. Trial uses 20% plus a two-score relapse check. Review Naruto and Spice and Wolf S2.')
todo('Strengthen Slow Burn when more of the rise comes late. Keep Cyberpunk and Meiji out. Decide if a sudden lift should hide Gentle Rise for Meiji.')
todo('Prioritize Staircase over single lifts when two distinct stable increases exist. Check In/Spectre S2 against a consistency-only change.')
todo('Give Collapse an exclusivity and persistence test. Keep Akashic accepted. Reject Goblin Slayer S2 and Naruto S1. Favor volatility for Dandadan. Avoid penalizing Nabari for remote events. Review Log Horizon’s recovered finale.')
todo('Revisit Late Fade in detail, especially 0.50 versus 0.917, competing Collapse splits and Haruhi’s late decline. Checklist only. Review Long Goodbye’s plateau test against Sakamoto.')
todo('Drop Final Boss’s prior-record requirement. Keep a record bonus. Review Spice and Wolf S1 and the Takt near tie.')
todo('Scale Landmine up to 10% of the season. Decide how to handle separated lows, neighbors and a final recovery. Compare Log Horizon S1, Vatican, Next Senki and the Haruhi movie.')
todo('Strengthen Midseason Abyss. Recheck Naruto S3, Takt and Goblin Slayer S1 before raising depth credit further.')
page('checklist2','Pre-commit checklist  /  Traits and open ideas','Review decisions   /   2 of 2')
h('Movement and volatility')
todo('Merge Sawtooth pauses from 0 to +0.25 only. Every real upward move needs +0.75. Preserve all five example outcomes. Decide on long pauses after seeing Vinland S1 and Naruto S2.')
todo('Give average absolute move a direct role in Heart Monitor strength. Compare Oregairu S1, Naruto S1–S2, Dandadan and Vinland S2. Decide whether Sawtooth should win when both qualify.')
todo('Promote Death Throes from T15 to a primary archetype. Review the proposed scoring with Goblin Slayer S2.')
h('Secondary traits')
todo('Keep Glass Cannon on the removal shortlist. It currently appears 11 times. Removing it would change 20 trait lists instead of 19, with no direct effect on winners.')
todo('Pilot Merchant compares E01 to all later episodes averaged together. Retain the lead above 1.50. Remove the requirement to tie or beat the later maximum.')
todo('Retire Go Big or Go Home. Give Your Eggcellence when more than 33.3% of all scores are at least 9. Use percentages without count minimums.')
todo('Give 10 or bust when at least 49% of the 9+ scores are 10. No qualifying 9+ score means no badge. Allow overlap with either other badge.')
todo('Give Absolute Peak when more than half reach 9 or at least one quarter are 10. Suppress Your Eggcellence under either route. Decide whether short runs bypass the general six-score rule.')
todo('Scene Merchant accepts A− or higher in an episode more than 0.50 below the overall mean. Bottle Specialist needs more than one recorded arc. Keep the two-thirds failure rule.')
todo('Sequel Syndrome starts at installment two. Display it on the later, worse run. Choose the minimum decline and whether movies and OVAs count as predecessors.')
todo('Post-climax Hangover ignores a fall from 10 landing above the running mean through that 10 minus 0.50. Equality counts. Preserve Dandadan’s other two events.')
todo('Open question for Big Swings. Keep it for directional movement or remove the reversal cap. The latter would add eight matches including Dandadan.')
h('Ideas still outside the main forecast')
todo('Try weak first three episodes as a secondary trait. Consider a smooth, low-amplitude wave for Spice and Wolf S2. Require repeated turns and define how much movement counts as small before scoring it.')
todo('Review Wistoria’s isolated E07, a possible boundary rule for Next Senki, and whether the current fallback is preferable to forcing a peak or a Landmine.')
tip('I would settle the peak boundary rules, the Collapse lookback and the Sawtooth pause length first. Each can change which patterns qualify before point weights even matter.')
showhead=['Primary rule','Draft 1','Trial','Trial evidence']
def render(key,title,cat,items):
 global y
 y=49
 linepara(title,20,True,navy,10)
 for kind,a in items:
  if kind=='p':linepara(a,10.5,False,ink,7,1.28)
  if kind=='small':linepara(a,9.25,False,muted,6)
  if kind=='note':box(a)
  if kind=='h':y+=3*f;linepara(a,12.3,True,teal,4)
  if kind=='t':
   if key=='overview' and a[0][-1]=='Goal?':
    grid(*a,fs=9.35,pad=3)
   else:grid(*a,fs=9.6,pad=3.6)
  if kind=='todo':
   if draw:c.setStrokeColor(HexColor(teal));c.setLineWidth(.9);c.rect(X+1,H-y-11*f,8*f,8*f,fill=0,stroke=1)
   y+=para(safe(a),X+16*f,y,w-16*f,10.4*f,False,ink,1.25)+8*f
  if kind=='g':plot(data[a]);y+=4
  if kind=='idx':
   for rn,i in enumerate([None]+order):
    ht=16*f
    rect(X,y,w,ht,navy if i is None else ('#eff5f4' if rn%2 else '#ffffff'))
    labels=['Installment','Full trial','Goal?','Page'] if i is None else [short(i),label(i,trial(i)),verdict(i),str(pg[i])]
    for col,(xp,z) in enumerate(zip([5,240,421,480],labels)):
     shade=('#ffffff' if i is None else (yncol.get(z,muted) if col==2 else (teal if col==0 else ink)))
     txt(X+xp,y+11.5*f,z,9.5*f,shade,col!=1 or i is None)
    if i is not None:link('item'+str(i),X,y,w,ht)
    y+=ht
  if kind=='s':
   i=a;s=data[i];y+=4
   if draw:c.bookmarkHorizontalAbsolute('item'+str(i),H-y+12)
   txt(X+w,y+12*f,'Goal met?    '+verdict(i),11.4*f,yncol.get(verdict(i),muted),True,True)
   linepara(short(i)+'    /    '+str(s['n'])+' scores',13.3,True,teal,3)
   if i in quotes:
    for seq,word in enumerate(quotes[i]):
     tag='Your note' if len(quotes[i])==1 else 'Your note '+str(seq+1)
     block='<b>'+tag+'</b><br/>'+safe(word).replace('\n\n','<br/>')
     hh=para(block,X+9,y+5,w-16,10.1*f,False,ink,1.26,measure=True)
     rect(X,y,w,hh+10,'#f0f5f6');rect(X,y,2.4,hh+10,teal)
     para(block,X+9,y+5,w-16,10.1*f,False,ink,1.26)
     y+=hh+15
    if goals[i]:
     htmltext='    ·    '.join('<b><font color="'+yncol[t]+'">'+t+'</font></b>&nbsp;&nbsp;'+safe(k) for t,k in goals[i])
     y+=para(htmltext,X,y,w,10.1*f,False,ink,1.22)+5
    else:linepara('Explanation requested. No preferred winner specified.',9.3,False,muted,4)
   else:linepara('No show-specific comment in the review messages.',9.3,False,muted,4)
   linepara('Draft 1    '+label(i,original(i),True)+'     →     Trial    '+label(i,trial(i)),10.6,True,navy,4)
   grid(showhead,showrows(i),[29,12,12,47],9.4,2.5)
   linepara(cases[i],10.3,False,ink,4)
   linepara(tagtext(i),9.6,True,teal,4)
   linepara('Mean '+F(s['M'])+'    /    Average move '+F(s['A'])+'    /    Winner changes on '+str(rob[i]['flips'])+' of '+str(rob[i]['total'])+' quarter-point edits.',9,False,muted,6)
   rect(X,y,w,.7,line);y+=11
yncol={'Y':teal,'N':'#9c391c'}
pg={i:j+1 for j,(key,_,__,items1) in enumerate(pages) for kind,i in items1 if kind=='s'}
for j,pageinfo in enumerate(pages):
 key,title,cat,items=pageinfo
 draw=False;f=1.10 if key.startswith('group') else 1.09
 while True:
  render(*pageinfo)
  if y<=798:break
  f-=.015
 print(j+1,key,round(f,3),round(y))
 draw=True;c.bookmarkPage(key);c.addOutlineEntry(('  /  '.join(short(i) for kind,i in items) if key.startswith('group') else title),key,0)
 rect(0,0,W,5,teal);txt(X,30,'FINGERPRINTS     /     02',9,teal,True);txt(W-X,30,cat,9,muted,True,True)
 render(*pageinfo)
 rect(X,810,w,.6,line)
 for xx,k,caption1 in [(0,'overview','Overview'),(68,'haruhi','Haruhi'),(122,'naruto','Naruto'),(175,'goalindex','Shows'),(226,'traits','Traits'),(270,'sensitivity','Sensitivity'),(341,'rules','Settings'),(402,'checklist','Checklist')]:
  txt(X+xx,825,caption1,8.3,teal,True);link(k,X+xx,814,43,15)
 txt(W-X,825,f'{j+1}  /  {len(pages)}',8.6,muted,True,True)
 c.showPage()
c.save()
