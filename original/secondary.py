from model import *
from collections import defaultdict
metadata=json.load(open('extra.json'))
eligible=[s for s in metadata if s['n']>=6]
shorts=sorted([s for s in metadata if 0<s['n']<6],key=lambda z:z['id'])
bytitle=defaultdict(list)
for e in metadata:
 if e['n']:bytitle[e['title']].append(e)
tnames=['','Scene Merchant','Clutch Finisher','Glass Cannon','Pilot Merchant','Comfort Watch','All Killer','Carried by Peaks','Stronger Together','Sequel Syndrome','Post-climax Hangover','Big Swings','Bottle Specialist','Anthology','Go Big or Go Home','Death Throes','Chaotic Opening','Chaotic Finish']
fnames=['Empty state','Too Early to Call','Simply good','Simply average','Simply bad']
def fb(x,win):
 if len(x)==0:return 0
 if len(x)<6:return 1
 if win:return None
 return 2 if mean(x)>=8 else 3 if mean(x)>=5 else 4
def ftext(s):
 a=fb(s['scores'],s['all'])
 return 'No fallback. A primary pattern wins.' if a==None else f'F0{a} {fnames[a]}. No primary winner. Mean {fmt(s["M"],4)} '+{2:'is at least 8.',3:'is at least 5 and below 8.',4:'is below 5.'}[a]
def fid(i):return f'T{i:02d}'
def gradeid(label):return next(j for j in range(1,18) if tnames[j].lower()==label.lower())
def pctile(x,p):
 o=sorted(x);pos=(len(o)-1)*p;j=int(pos);return o[j]+(pos-j)*(o[min(j+1,len(x)-1)]-o[j])
def both(title):
 z=bytitle[title];ms=[mean(y['scores']) for y in z]
 if len(z)<3:return False,f'{len(z)} nonempty installment'+('s' if len(z)>1 else '')+'. Needs ≥3 in combined view.'
 end=ms[0]-ms[-1];ok=all(t<-.10-eps for t in moves(ms)) and end>=1-eps
 return ok,' → '.join(fmt(v) for v in ms)+f'. First minus last {fmt(end)}. Each must drop >0.10, total ≥1.'
def swings(x):
 out=[];i=0
 while i<len(x)-1:
  if x[i+1]>=x[i]:i+=1;continue
  j=i
  while j<len(x)-1 and x[j+1]<=x[j]:j+=1
  if x[i]-x[j]>=.75-eps:out.append((i,j,x[i],x[j],x[i]-x[j]))
  i=j
 return out
def death(x,k):
 n=len(x);start=n-int(n/3+.5);ds=swings(x);selected=[]
 for j in range(2,len(ds)):
  a,b,c=ds[j-2:j+1]
  if c[1]<start:continue
  selected=[a,b,c]
  if a[2]>b[2]>c[2] and a[3]<b[3]<c[3] and a[4]>b[4]>c[4] and c[4]<=a[4]/2+eps and (c[2]+c[3])/2<=mean(x[:k])-1+eps:
   return True,'Drops '+', '.join(fmt(r[4]) for r in selected)+f'. Highs fall, lows rise. Final midpoint {fmt((c[2]+c[3])/2)} vs. opening {fmt(mean(x[:k]))}. Last drop ≤half the first.'
 if not selected:return False,f'{len(ds)} drops ≥0.75. Need three in sequence with the third low in the final third.'
 return False,'No qualifying triple. Last sizes '+', '.join(fmt(r[4]) for r in selected)+'. Need falling highs, rising lows, last ≤half first and final midpoint ≥1 below opening.'
def seriesrecord(i):
 s=data[i];e=eligible[i];x=s['scores'];assert x==e['scores'];n=len(x);M=s['M'];A=s['A'];S=s['S'];k=s['k'];out={}
 def record(a,ok,txt):out[a]=('Yes' if ok else 'No',txt)
 scenes=[q for q in e['scenes'] if q['grade'] in ('S-','S','S+','S++')]
 hot=[q for q in scenes if q['s']<M-.5-eps]
 record(1,bool(hot),f'Needs a visible S− or better scene below {fmt(M-.5,4)} (mean − 0.50). '+(', '.join(f'{ep(z["idx"]+1)} {z["grade"]} at {fmt(z["s"])}' for z in scenes)+'.' if scenes else 'No such grade recorded.'))
 arcs=[(a['start'],x[a['start']:a['start']+a['length']]) for a in e['validArcs']];nc=len(arcs)
 shifts=[(j+len(z),z[-1]-mean(z[:-1])) for j,z in arcs]
 for a,direction in [(2,1),(12,-1)]:
  good=[ep(b) for b,d in shifts if direction*d>=.75-eps]
  record(a,nc>=3 and len(good)*3>=nc*2, f'{len(good)}/{nc} arc endings' + (' ('+', '.join(good)+')' if good else '') + (' beat' if a==2 else ' trail')+' their prior arc mean by ≥0.75. Need ≥3 arcs, ≥⅔ passing.' if nc else 'No valid multi-score arcs. Needs ≥3 real arcs, with ≥⅔ ending ≥0.75 '+('above' if a==2 else 'below')+' prior arc mean.')
 l=pctile(x,.1);h=pctile(x,.9)
 record(3,h>=9-eps and l<M-1.30-eps and S>1+eps,f'90th percentile {fmt(h)} (need ≥9), 10th {fmt(l)} (need <{fmt(M-1.30,4)}, mean − 1.30), spread {fmt(S,4)} (need >1).')
 gap=x[0]-mean(x[1:]);record(4,x[0]==max(x) and gap>1.5+eps,f'Premiere {fmt(x[0])} must equal maximum {fmt(max(x))}. Its lead over all later scores’ mean is {fmt(gap,4)} (need >1.50).')
 record(5,A<=.73+eps and S<1-eps,f'Average absolute move {fmt(A,4)} (need ≤0.73). Population spread {fmt(S,4)} (need <1).')
 peers=[q['M'] for q in data if q['name']!=s['name'] and not q['dropped']]
 cutoff=pctile(peers,.75) if len(peers)>=8 else 8
 hits=sum(z>=cutoff-eps for z in x)
 record(6,hits*5>=4*n,f'{hits}/{n} scores ({perc(hits/n)}) reach {fmt(cutoff,5)}, the 75th percentile of {len(peers)} other eligible installment means. Need ≥80%.')
 cap=max(1,int(n/8+.5));drop=sorted([v for v in x if v>=max(x)-.5-eps],reverse=True)[:cap];rest=sorted(x)[:-len(drop)];loss=M-mean(rest);bound=drop[-1];partial=x.count(bound)>drop.count(bound)
 trim=(', '.join(fmt(t) for t in drop) if not partial else ', '.join([fmt(t) for t in drop if t>bound]+[f'{drop.count(bound)} of {x.count(bound)} tied at {fmt(bound)}']))
 record(7,loss>=.40-eps,f'Remove {trim} (within 0.50 of best, cap {cap}). Mean {fmt(M,4)} → {fmt(mean(rest),4)}. Loss {fmt(loss,4)} needs ≥0.40.')
 official=e['official'];record(8,official!=None and official-M>=1-eps, f'Official score {fmt(official)} minus episode mean {fmt(M,5)} = {fmt(official-M,5)}. Need ≥1.00.' if official!=None else 'No numeric official score.')
 out[9]=('Combined',both(s['title'])[1]+' '+('Passes for the title.' if both(s['title'])[0] else ''))
 falls=[ep(j+1) for j,y in enumerate(moves(x)) if x[j]>=M+1-eps and y<=-1.50+eps]
 record(10,len(falls)>=2, f'Count {len(falls)}. Need ≥2 scores of at least {fmt(M+1,4)} (mean + 1) followed by a fall ≥1.50.'+(' Starts at '+', '.join(falls)+'.' if falls else ''))
 total,rev,rate,*_=beats(x)
 record(11,A>1.425+eps and rate<.50-eps,f'Average move {fmt(A,4)} (need >1.425). {rev} reversals among {total} moves ≥0.75, rate {perc(rate)} (need <50%).')
 if nc>=3:
  flat=[v for j,z in arcs for v in z];sw=sd([mean(z) for j,z in arcs for v in z]);sc=sd(flat)
  record(13,sw>.8+eps and sw>.80*sc+eps,f'{nc} arcs. Length-weighted spread of arc means {fmt(sw,4)} must beat 0.80 and {fmt(.8*sc,4)} (80% of covered score spread).')
 else:record(13,False,f'Valid arcs {nc}. Need ≥3 before comparing the spread of arc means with the spread of covered scores.')
 nine=sum(z>=9 for z in x);ten=x.count(10)
 record(14,nine>=4 and ten>=3 and 2*ten>=nine,f'Scores ≥9 total {nine}, including {ten} tens. Need ≥4 at 9+, ≥3 tens and ≥50% tens among 9+ scores.')
 record(15,*death(x,k))
 w=int(n/3+.5)
 for a in [16,17]:
  start=a==16;z=x[:w] if start else x[-w:];other=x[w:] if start else x[:-w];local=movement(z);rem=movement(other);turns=beats(z)[1]
  record(a,min(len(z),len(other))>=4 and local>=1.14-eps and local>=rem*1.5-eps and turns>=2 and (start or not s['unfinished']), (f'{w} and {n-w} scores. Both parts need ≥4.' if w<4 else f'{ran(1,w) if start else ran(n-w+1,n)} average move {fmt(local,4)} needs ≥1.14 and ≥{fmt(rem*1.5,4)} (1.5 × rest). {turns} turns, need ≥2.'))
 assert len(out)==17
 return out
results=[seriesrecord(i) for i in range(len(data))]
def passed(i):return {a for a,(ok,txt) in results[i].items() if ok=='Yes'}
def prev(i):return {gradeid(t) for t in eligible[i]['oldT']}
def tn(a):return fid(a)+' '+tnames[a]
def tlist(z):return ', '.join(tn(j) for j in sorted(z)) or 'None'
def marks(i):return 'Traits   /   '+tlist(passed(i))+('   ·   T09 for the combined title only' if both(data[i]['title'])[0] else '')
def tchanges(i):
 oldids=prev(i);current=passed(i)
 return 'Kept   '+tlist(oldids&current)+'   •   Gained   '+tlist(current-oldids)+'   •   Lost   '+tlist(oldids-current)
def trows(i):
 t=results[i];return [[tn(a),t[a][0] if a!=9 else ('Title yes' if both(data[i]['title'])[0] else 'Title no'),t[a][1]] for a in range(1,18)]
def changer():
 for i,s in enumerate(data):
  if not s['all']:s['new'][0]['name']=fnames[fb(s['scores'],False)]
  wins=checks[i]['wins']
  if 'Mixed run' in wins:
   assert min(abs(s['M']-5),abs(s['M']-8))>.25/s['n']
   wins[fnames[fb(s['scores'],False)]]=wins.pop('Mixed run')
 notes[1]='The minimum of 7.82 is 1.12 below the season mean. Average movement of 0.766 also misses the quiet limit of 0.73. The revised F02 uses the 8.94 mean alone. All Killer checks a separate, personal cutoff.'
 notes[12]='The middle trails the weaker edge by 0.595. Neither high stretch reaches the 8.885 peak requirement. The mean is 8.135, so F02 applies even though only eight of thirteen episodes reach 8.'
changer()
def info(i):
 s=data[i];t=checks[i];winner=s['new'][0]['name'];n=s['n'];k=s['k']
 return f'{n} scores. Mean {F(s["M"])}. Population spread {F(s["S"])}. Average absolute change {F(s["A"])}. Correlation with episode number {fmt(s["r"])}. Opening ({ran(1,k)}) {F(s["O"])}  ·  Middle ({ran(k+1,n-k)}) {F(s["C"])}  ·  Ending ({ran(n-k+1,n)}) {F(s["E"])}.',f'{winner} stays first in {t["wins"][winner]}/{t["total"]} edits.'
def fall(s):return ftext(s)
if __name__=='__main__':
 for i in order:print(short(i),marks(i), 'old',sorted(prev(i)))
 print('totals',sum(len(passed(i)) for i in order),sum(bool(passed(i)) for i in order),sum(prev(i)!=passed(i) for i in order))
 for a in range(1,18):print(tn(a),[short(i) for i in order if a in passed(i)])
 print('T09',[(k,both(k)) for k in bytitle if both(k)[0]])
def titlecase(i):
 s=data[i]
 if len(bytitle[s['title']])<3:return ''
 return 'T09 combined only   /   '+', '.join(r['season']+' '+fmt(mean(r['scores']),4) for r in bytitle[s['title']])+'.'
def arcinfo(i):
 s=eligible[i];arcs=s['validArcs'];x=s['scores']
 if not arcs:
  return 'The app marks these arc boundaries as estimated, so they are excluded.' if len(s['arcs']) else 'No recorded arc boundaries are available.'
 return 'Real arcs, final score minus earlier arc mean   /   '+', '.join(ran(a+1,b)+' '+('+' if x[b-1]>mean(x[a:b-1]) else '')+fmt(x[b-1]-mean(x[a:b-1])) for r in arcs for a,b in [(r['start'],r['start']+r['length'])])+'.'
def frows(i):
 s=data[i];n=s['n'];a=fb(s['scores'],s['all'])
 return [[f'F0{j} '+fnames[j],'Yes' if j==a else 'No',f'{n} scores. Requires 1–5.' if j==1 else ('Blocked by '+s['new'][0]['name']+'. ' if s['all'] else 'No primary match. ')+f'Mean {fmt(s["M"],4)}. '+['','','Needs ≥8.','Needs ≥5 and <8.','Needs <5.'][j]] for j in range(1,5)]
def frlist():
 return [[f'F0{a} '+fnames[a],str(sum(fb(s['scores'],len(s.get('all',[])))==a for s in data+shorts)),['','1–5 scores. With no scores, show an empty state.','No primary winner and mean ≥8. No percentage test.','No primary winner and mean ≥5 but <8.','No primary winner and mean <5.'][a]] for a in range(1,5)]
def shorttable():
 return [[s['id'],str(s['n']),', '.join(fmt(v) for v in s['scores']),'F01'+(' · dropped' if s['dropped'] else '')] for s in shorts]
def flist():
 return [[short(i),fmt(data[i]['M'],4),f'F0{fb(data[i]["scores"],False)} '+data[i]['new'][0]['name'],', '.join(fid(a) for a in sorted(passed(i))) or 'None'] for i in order if not data[i]['all']]
def tallies():
 return [[tn(a),str(sum(a in prev(i) for i in order)) if a<=11 and a!=9 else ('1 title' if a==9 else '—'),str(sum(a in passed(i) for i in order)) if a!=9 else '1 title',(', '.join(short(i) for i in order if a in passed(i)) or 'None') if a!=9 else 'Goblin Slayer, combined only. Season 1 → Movie 1 → Season 2.'] for a in range(1,18)]
traitintro='Each trait is an independent yes/no test worth zero headline points. “Title” refers to a combined review. The table compares the repository’s original traits with the draft at the same episode scores.'
traitcount='55 installment traits across 26 of the 39 eligible installments. Compared with the repository, 18 installments change their trait list. There are 24 gains and 6 losses. T09 is counted separately.'
fintro='31 installments have a primary winner. The other 19 receive one fallback each, including the 11 with fewer than six scores. Your updated F02 uses the mean alone. Only T06 All Killer still requires 80% of scores at or above its personal cutoff.'
tcols=['Trait','Result','Observed values and requirement']
tc=['Trait','Old','Draft','Draft matches']
fh=['Fallback','Count','When it applies']
shcols=['Short installment','Count','Scores in order','Result']
fcols=['Eligible installment','Mean','Fallback','Traits']
tguide=[
('Scenes and arcs','T01 assumes the scene markers are visible and uses the highest recorded grade per episode from the Average row. T02, T12 and T13 use recorded arcs of ≥2 scored episodes. The app excludes estimated boundaries. Uncovered episodes are ignored. T13 was a primary pattern in the repository.'),
('Personal comparisons','Percentiles use linear interpolation. T06 excludes the same title, dropped shows and installments below six scores. If there are fewer than eight peers, the cutoff is 8. T07 removes no more than the score count divided by eight, rounded to nearest with halves up, minimum one.'),
('Combined view','T09 needs ≥3 nonempty installments, including movies and OVAs, in viewing order. Each mean must fall by more than 0.10 with ≥1 total loss. Short runs can contribute to a combined review without earning individual traits.'),
('Provisional traits','T15 uses successive uninterrupted declines of ≥0.75, with the third low in the final third. Highs fall and lows rise. The last drop is at most half the first and its midpoint is ≥1 below the opening mean. T16 and T17 use rounded thirds, at least four scores per part and local direction changes among moves ≥0.75. T17 requires completion.')]
method[0]=('What was compared','The original repository and the same Draft 1 primary patterns as before, with T01–T17 and your revised F01–F04. The 39 eligible installments cover 27 titles and 636 scores. A22 Flatline also had zero draft matches. Eleven shorter runs appear under F01.')
method[-1]=('Limits of the edit check','Each test changes one score by ±0.25 within 0–10, then restores the original. The 1,234 edits measure primary match and headline sensitivity. Trait results are for the original scores only.')
