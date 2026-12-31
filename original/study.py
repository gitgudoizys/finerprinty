from calc import *
from collections import Counter
data=json.load(open('results.json'))
def fmt(v,p=3):return f'{v:.{p}f}'.rstrip('0').rstrip('.').replace('-','−')
def perc(v):return f'{100*v:.1f}%'
def ep(i):return f'E{i:02d}'
def ran(i,j):return ep(i)+'–'+ep(j) if j!=i else ep(i)
def aid(t):return f'A{t:02d}'
def peaklabel(p):return ran(p[0]+1,p[1])
def span(q):
 a=q['id']
 if 5<=a<=9:return 'After '+ep(q['b'])
 if a in (10,11):return 'Breaks after '+', '.join(ep(r[0]) for r in q['levels'][:-1])
 if a in (13,14,15):return ', '.join(peaklabel(p) for p in sorted(q['peaks'][:2] if a==14 else q['peaks']))
 if a==19:return str(q['rev'])+' reversals'
 if a==20:return 'Repeated climbs'
 if a==18:return 'Middle vs. ends'
 if not a:return 'No primary match'
 return 'Whole run'
def robust():
 out=[]
 for s in data:
  x=s['scores'];base=calc(x)
  assert json.loads(json.dumps(base['new']))==s['new']
  cnt=Counter();win=Counter();tot=0
  for j,xj in enumerate(x):
   for dv in (-.25,.25):
    if not 0<=xj+dv<=10:continue
    y=x[:];y[j]+=dv;w=calc(y)['new'];tot+=1
    cnt.update([q['id'] for q in w]);win.update([w[0]['name']])
  out.append({'keep':dict(cnt),'wins':dict(win),'total':tot})
 assert sum(q['total'] for q in out)==1234
 json.dump(out,open('keep.json','w'))
def peaks(x):
 K=min(7.5,median(x));i=0;groups=[];allruns=[]
 while i<len(x):
  if x[i]<=K:i+=1;continue
  j=i+1
  while j<len(x) and x[j]>K:j+=1
  t=x[i:j];s=sum(t)-len(t)*K;p=(i,j,mean(t),s,max(t))
  if len(t)>=2:
   allruns.append(p)
   if mean(t)>=mean(x)+.75-eps and s>=1.5-eps:groups.append(p)
  i=j
 best=[]
 for p in sorted(groups,key=lambda y:-y[3]):
  left=max([q for q in best if q[0]<p[0]],default=None);right=min([q for q in best if q[0]>p[0]],default=None)
  if (not left or min(left[2],p[2])-mean(x[left[1]:p[0]])>=1-eps) and (not right or min(right[2],p[2])-mean(x[p[1]:right[0]])>=1-eps):best.append(p)
 return K,allruns,best
def beats(x):
 leg=[];tot=0;last=-1
 for i,y in enumerate(moves(x)):
  if abs(y)<.75:continue
  tot+=1
  if leg and y*leg[-1][0]>0:leg[-1][0]+=y;leg[-1][1]+=i-last
  else:leg.append([y,i-last])
  last=i
 rev=max(0,len(leg)-1);rate=rev/max(1,tot-1);cov=tot/(len(x)-1)
 sev=mean([min(3,abs(a[0]),abs(b[0])) for a,b in zip(leg,leg[1:])]) if rev else 0
 speed=mean([1/max(a[1],b[1]) for a,b in zip(leg,leg[1:])]) if rev else 0
 return tot,rev,rate,cov,sev,speed
def saw(x):
 ds=moves(x);hits=set();cl=[];cr=[];parts=[]
 for i,y in enumerate(ds):
  if y> -1.25:continue
  j=i
  while j and ds[j-1]>=.5:j-=1
  if i-j>=2:hits.update(range(j,i+2));cl.append(x[i]-x[j]);cr.append(-y);parts.append(ran(j+1,i+2))
 return len(hits),len(cl),parts,cl,cr
def reasons(s,a):
 x=s['scores'];n=len(x);M,S,A,O,C,E,r,G,k=[s[t] for t in ['M','S','A','O','C','E','r','G','k']]
 if a<=4:
  sign=1 if a in (1,3) else -1
  if sign*(E-O)<=0:return f'Ending minus opening is {fmt(E-O)}. Requires a '+('rise.' if sign>0 else 'fall.')
  if a<=2 and (G<.75-eps or G>1.33+eps):return f'Opening-to-ending gap {fmt(G)} falls outside 0.75–1.33.'
  if a>=3 and G<=1.33+eps:return f'Opening-to-ending gap {fmt(G)} must exceed 1.33.'
  if min(sign*(C-O),sign*(E-C))<.15*G-eps:
   return f'The smaller directed change is {fmt(min(sign*(C-O),sign*(E-C)),4)}. Both need at least {fmt(.15*G,4)} (15% of the gap).'
  if sign*r<.45-eps:return f'Correlation with episode number is {fmt(r)}. Needs '+('at least +0.45.' if sign>0 else '−0.45 or lower.')
  assert s['veto']
  b=s['veto'][0];return f'After {ep(b)}, a flat tail and {perc(s["splits"][b-2]["fit"])} fit beat a straight line ({perc(r*r)}) by at least 10 percentage points.'
 if a<=9:
  downwards=a>=7;cut=1.25 if a>=8 else 1
  if a==6 and E-max(O,C)<.75-eps:return f'End minus the stronger earlier window is {fmt(E-max(O,C))}. Needs at least +0.75.'
  if a==7 and O-max(C,E)<.75-eps:return f'Opening minus the stronger later window is {fmt(O-max(C,E))}. Needs at least +0.75.'
  if a==9:
   if s['sup']:
    q=max(s['sup'],key=lambda q:q['pts'])
    return f'Blocked by a qualifying late Collapse. Best pre-priority score {q["pts"]:.2f} after {ep(q["b"])} is excluded from ranking.'
   if C<O-.5-eps:return f'Middle trails opening by {fmt(O-C)}. Maximum allowed is 0.50.'
   if C-E<.75-eps:return f'Middle minus ending is {fmt(C-E)}. Needs at least 0.75.'
  zs=[q for q in s['splits'] if {5:3*q['b']<2*n,6:3*q['b']>=2*n,7:3*q['b']<=n,8:3*q['b']>n,9:3*q['b']>=2*n}[a]]
  zs=[q for q in zs if q['s']==(-1 if downwards else 1) and q['g']>eps]
  if not zs:return 'No '+('downward' if downwards else 'upward')+' split in the required part of the run.'
  jmin={5:.75,8:1.25}.get(a,0);dmin=.5 if a in (5,8) else 0
  for fn,explain in [(lambda q:q['g']>=cut-eps,lambda:f'Largest mean gap in the allowed window {fmt(max(q["g"] for q in zs))} needs at least {cut:.2f}.'),(lambda q:q['j']>=jmin,lambda:f'Among large enough gaps, best directed jump {fmt(max(q["j"] for q in zs))} needs at least {jmin:.2f}.'),(lambda q:q['d']>=dmin,lambda:f'Best remaining move from the recent median is {fmt(max(q["d"] for q in zs))}. Needs {dmin:.2f}.'),(lambda q:q['ok'],lambda:'No remaining break has two supporters and at least half per side'+(' plus two thirds of the tail.' if downwards else '.')),(lambda q:a!=5 or E>=q['u']+.50-eps,lambda:'No remaining split ends 0.50 above its earlier mean.')]:
   subset=[q for q in zs if fn(q)]
   if not subset:return explain()
   zs=subset
  raise Exception((a,s['id'],zs))
 if a in [10,11]:
  L=max(2,math.ceil(.16*n))
  return f'No qualifying set of three or more '+('rising' if a==10 else 'falling')+f' levels. Each needs ≥{L} scores, spread ≤0.80 and steps ≥1.25, plus a fit gain.'
 if a==12:
  lift=x[-1]-mean(x[:-1]);margin=x[-1]-max(x[:-1]);bound=max(.75,1.25*movement(x[:-1]))
  return f'Finale vs. prior mean {fmt(lift)} (must exceed 1.55), vs. prior best {fmt(margin)} (must exceed {fmt(bound)}).'
 if 13<=a<=15:
  K,groups,best=peaks(x);num=len(best)
  if a==13:
   if num==0:return 'No consecutive stretch above the floor meets both mean and surplus cutoffs.'
   if num>1:return 'Multiple independent peaks take priority.' if any(y['id'] in (14,15) for y in s['new']) else 'No single dominant interior peak. Both ends form peaks.'
   p=best[0]
   if not p[0] or p[1]==n:return 'The only qualifying streak touches an endpoint.'
   return f'Peak mean {fmt(p[2])} needs at least {fmt(max(O,E)+.60)} to clear both ends.'
  if a==14:
   if num<2:return f'Found {num} of 2 required independent peaks.'
   if any(y['id']==15 for y in s['new']):return 'A competitive third peak gives Mountain Range priority.'
   return 'Both peaks touch the edges, so the draft checks for a low middle instead.'
  return f'Found {num} of 3 required independent peaks.' if num<3 else 'The third peak falls short on relative height or surplus.'
 if a==16:
  i=x.index(min(x));rest=x[:i]+x[i+1:]
  if i==0 or i==n-1:return 'The lowest score is on an edge. An isolated low needs both neighbors.' if x.count(min(x))==1 else 'Several scores tie for the minimum. The low must be isolated by 1.50.'
  if min(rest)-x[i]<1.5:return f'Lowest score is only {fmt(min(rest)-x[i])} below the next lowest. Needs at least 1.50.'
  if sd(rest)>.75:return f'Spread after removing the lowest score is {fmt(sd(rest))}. Maximum allowed is 0.75.'
  if median(rest)-x[i]<2.5:return f'Low trails remaining median by {fmt(median(rest)-x[i])}. Needs 2.50.'
  return 'A neighbor is more than 1 point from the remaining median.'
 if a in [17,18]:
  dep=min(O,E)-C
  if dep<.75-eps:return f'Weaker edge minus middle is {fmt(dep)}. Needs at least 0.75.'
  if a==18:return 'Fewer than two middle scores lie 0.75 below both edges.'
  v,i=min(((x[j-1]+x[j])/2,j) for j in range(k+1,n-k))
  if abs(x[i-1]-x[i])>.75:return f'The lowest middle pair differs by {fmt(abs(x[i-1]-x[i]))}. Maximum allowed is 0.75.'
  if min(O,E)-v<1.5-eps:return f'The low pair trails the weaker edge by {fmt(min(O,E)-v)}. Needs 1.50.'
  if E<O-1-eps:return 'Ending more than a point below opening.'
  if sum(d<=-.5 for d in moves(x[:i]))<2 or sum(d>=.5 for d in moves(x[i:]))<2:return 'Needs two falls before the low pair’s midpoint and two rises after, each at least 0.50.'
  return f'Correlations on the two sides are {fmt(corr(x[:i]))} and {fmt(corr(x[i:]))}. Need ≤−0.70 and ≥0.70.'
 if a==19:
  tot,rev,rate,cov,_,_=beats(x)
  return ' · '.join(k for cond,k in [(A<=1.14+eps,f'Average move {fmt(A,4)} needs >1.14'),(rev<3,f'{rev} reversals need ≥3'),(cov<.6,f'{perc(cov)} of moves retained, need 60%'),(rate<.55,f'{perc(rate)} reversal rate, need 55%')] if cond)+'.'
 if a==20:
  hits,count,*_=saw(x);return f'Cycle count {count}, covering {hits}/{n} scores. Needs ≥2 cycles covering at least a third.'
 if a==21:
  if M<7.75:return f'Mean {fmt(M)} needs at least 7.75.'
  return f'Spread {fmt(S)} misses <0.52. Alternate route needs minimum ≥{fmt(M-1)} and movement ≤0.73, observed {fmt(min(x))} and {fmt(A)}.'
if __name__=='__main__':
 robust()
 for s in data:
  for a in range(1,22):
   if a not in [m['id'] for m in s['new']]:assert reasons(s,a)
 for i,r in enumerate(json.load(open('keep.json'))):
  if i in [10,29,23,25,28,8,3,22,27,35]:print(i,r)
