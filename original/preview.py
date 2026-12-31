from secondary import *
from copy import deepcopy
import inspect
# The previous simulation is read only. Adapt its peak finder for the new length floor.
source=inspect.getsource(other)
source=source[source.index(' K=min'):source.index(' i=x.index(min(x))')]
source=source.replace('len(t)>=2','len(t)>=max(2,math.ceil(.12*n))')
exec('def findpeaks(x,n,M,O,E,add):\n'+source)
BASE=['']+names[1:13]+['Singular Peak','Double Peak','Triple Peak']+names[16:23]+['Shooting Star','Death Throes']
def peakname(n):return (['','Singular','Double','Triple','Quadruple','Quintuple','Sextuple'][n] if n<=6 else str(n))+' Peak'
def group(m):
 if m['id']==15:return peakname(len(m['peaks']))
 return BASE[m['id']]
def plain(q):return q['name']
def makeid(i):return short(i)
def goodclimb(ds):
 return sum(d>=.75 for d in ds)>=2 and all(0<=d<=.25 or d>=.75 for d in ds)
def saw2(x):
 ds=moves(x);covered=set();cy=[]
 for i,v in enumerate(ds):
  if v> -1.25:continue
  j=i
  while j and (0<=ds[j-1]<=.25 or ds[j-1]>=.75):j-=1
  while j<i and ds[j-1+1]<=.25:j+=1
  if goodclimb(ds[j:i]):cy.append((j,i,x[i]-x[j],-v));covered.update(range(j,i+2))
 return cy,len(covered)
def star(x,minlead=.75):
 n=len(x);L=math.ceil(.33*n);pad=math.ceil(.15*n)
 best=[]
 for i in range(pad,n-pad-L+1):
  j=i+L;m=mean(x[i:j]);u=mean(x[:i]);v=mean(x[j:]);r=mean(x[:i]+x[j:]);gap=m-max(u,v);g=m-r
  if gap<minlead-eps or gap<=eps:continue
  cover=sum(t>max(u,v)+eps for t in x[i:j])/L
  pts=45+50*(.50*up(gap,.75,2.5)+.30*cover+.20*down(sd(x[:i]+x[j:]),.5,1.75))
  best.append(dict(id=23,pts=pts,qty=L,reg=ran(i+1,j),u=u,v=v,m=m,gap=gap,cover=cover))
 return max(best,key=lambda t:t['pts'],default=None)
def land(x,relax=False):
 n=len(x);o=[]
 for l in range(1,max(1,n//10)+1):
  for i in range(1,n-l):
   j=i+l;r=x[:i]+x[j:];z=max(x[i:j]);m=median(r)
   gap=min(r)-z;d=m-z;t=sd(r);h=max(abs(x[i-1]-m),abs(x[j]-m))
   if gap>= (1.25 if relax else 1.5)-eps and d>=(2 if relax else 2.5)-eps and t<=(.85 if relax else .75)+eps and h<=(1.50 if relax else 1)+eps:
    pts=50+50*(.35*up(d,2.5,5)+.30*down(t,0,.75)+.20*up(gap,1.5,4)+.15*down(h,0,1))
    o.append(dict(id=16,reg=ran(i+1,j),qty=l,pts=pts))
 return o
def cuts(s,z):
 x=s['scores'];b=z['b'];q=s['splits'][b-2];u=q['u'];v=q['v']
 previous=any(max(x[j:j+2])<=v+eps for j in range(b-1))
 rebound=x[b+1]>u-.5+eps
 rival=any(x[j]-x[j+1]>=2.5-eps and max(x[j+2:min(j+5,b)])>=x[j]-.5-eps for j in range(b-2))
 return previous,rebound,rival
def trial(i,full=True,wind=.20,lead=.75,penalty=15,hm=.40,fade=1.0,hold=True,relax=False,collapse=True,compress=True,star_on=True,death_on=True,stair=True,ab=True):
 s=data[i];x=s['scores'];n=len(x);M=s['M'];O=s['O'];C=s['C'];E=s['E'];A=s['A'];out=[]
 def add(a,cs,qty,**kw):
  l,h,w=rules[a];pts=l+(h-l)*sum(v*r for v,r in zip(w,cs))/100
  pp=kw['peaks'];ps=pp[:2] if a==14 else pp
  hi=set(j for p in ps for j in range(p[0],p[1]))
  rivals=[j+1 for j,t in enumerate(x) if j not in hi and t>=min(p[2] for p in ps)-1-eps]
  fees=(penalty*bool(rivals)+10*(len(hi)*2>n)) if full else 0
  out.append(dict(id=a,qty=qty,pts=max(l,pts-fees),raw=pts,**kw,reg=' + '.join(peaklabel(p) for p in sorted(ps)),rivals=rivals))
 findpeaks(x,n,M,O,E,add)
 for oldq in s['all']:
  q=deepcopy(oldq);a=q['id'];b=q['b']
  if a in (9,12,13,14,15,16,20):continue
  if a==5:
   if b<math.ceil(wind*n-eps):continue
   u=mean(x[:b])
   if full and hold and any(max(x[j:j+2])<u+.50-eps for j in range(b,n-1)):continue
  if full:
   if a==8 and collapse:
    prv,reb,riv=cuts(s,q)
    if prv or reb:continue
    if riv:q['pts']=max(50,q['pts']-15)
   if a==3:q['pts']=min(85,q['pts']+10*max(0,(E-C)/(E-O)-.5)*2)
   if a==19:q['pts']=45+(1-hm)*(q['pts']-45)+55*hm*up(A,1.14,2.0)
   if a==18 and ab:q['pts']+=22.5*(up(min(O,E)-C,.75,2)-q['cs'][0])
  out.append(q)
 if not any(q['id']==8 and 3*q['b']>=2*n for q in out) and C>=O-(fade if full else .5)-eps and C-E>=.75-eps:
  for q in s['splits']:
   if 3*q['b']>=2*n and q['ok'] and q['s']==-1 and q['g']>=1.25-eps and min(q['j'],q['d'])>=0:
    pts=45+45*(.35*up(q['g'],1.25,3)+.3*up(q['p'],.5,1)+.2*down(abs(O-C),0,1.25)+.15*q['fit'])
    out.append(dict(id=9,pts=pts,b=q['b'],qty=q['left']+q['right']))
 lift=x[-1]-mean(x[:-1]);rec=x[-1]-max(x[:-1])
 if lift>1.55+eps:out.append(dict(id=12,pts=50+40*up(lift,1.55,4)+10*up(rec,0,3),qty=1,reg=ep(n)))
 out.extend(land(x,relax))
 cy,hits=saw2(x)
 size=n
 if compress:
  size-=sum(0<=d<=.25 for d in moves(x))
  hits-=sum(0<=d<=.25 for j,k,*v in cy for d in moves(x[j:k+1]))
 if len(cy)>=2 and 3*hits>=size:
  pts=50+50*(.35*hits/size+.20*up(mean([a[2] for a in cy]),1,3)+.25*up(mean([a[3] for a in cy]),1.25,3.5)+.20*up(len(cy)/size,0,.25))
  out.append(dict(id=20,pts=pts,qty=hits,reg=', '.join(ran(a+1,b+2) for a,b,*v in cy)))
 t=star(x,lead)
 if star_on and t:out.append(t)
 if death_on and 15 in passed(i):
  a,b,c=swings(x)[-3:];p=50+15*(up(a[4],.75,4)+up(1-c[4]/a[4],.5,1)+up(O-(c[2]+c[3])/2,1,3))
  out.append(dict(id=24,qty=6,pts=p,reg=ran(a[0]+1,c[1]+1)))
 out.sort(key=lambda q:(-q['pts'],-q['qty'],q['id']))
 uniq={}
 for q in out:uniq.setdefault(group(q),q)
 if full and stair and 'Staircase' in uniq and out[0]['id'] in [1,3,5,6]:
  otherwins=[m for m in uniq.values() if m['id'] not in [1,3,5,6]]
  first=group(otherwins[0])
  uniq={first:uniq[first],**uniq}
 return uniq
def original(i):return {group(q):q for q in data[i]['new'] if q['id']}
def head(i,d):return next(iter(d),fnames[fb(data[i]['scores'],False)])
def actual(i):return data[i]['new'][0]['name']
def newtraits(i,remove=False,weak=False,skip=False,one=False):
 s=data[i];e=eligible[i];x=s['scores'];n=len(x);M=s['M']
 ts={tnames[a] for a in passed(i) if a not in [1,4,9,10,12,14,15]}
 def yes(k,c):
  if c:ts.add(tnames[k] if type(k)==int else k)
 if remove:ts.discard(tnames[3])
 yes(1,any(t['grade'] in ['A-','A','A+','S-','S','S+','S++'] and t['s']<M-.5-eps for t in e['scenes']))
 yes(4,x[0]-mean(x[1:])>1.5+eps)
 arcs=[x[z['start']:z['start']+z['length']] for z in e['validArcs']]
 yes(12,len(arcs)>1 and 3*sum(mean(u[:-1])-u[-1]>=.75-eps for u in arcs)>=2*len(arcs))
 series=[r for r in bytitle[s['title']] if not skip or r['n']>=6]
 pos=next(j for j,r in enumerate(series) if r['id']==e['id'])
 if pos>0:
  drop=mean(series[pos-1]['scores'])-M
  yes(9,drop>.10+eps if weak else drop>=1-eps)
 nine=sum(y>=9 for y in x);ten=x.count(10)
 absolute=nine*2>n or ten*4>=n
 yes('Absolute Peak',absolute);yes('Your Eggcellence',nine*1000>333*n and not absolute)
 yes('10 or bust',nine>0 and ten*100>=49*nine)
 hits=[j+1 for j,v in enumerate(moves(x)) if x[j]>=M+1-eps and v<=-1.5+eps and (x[j]!=10 or x[j+1]<=mean(x[:j+1])-.5+eps)]
 yes(10,len(hits)>=2)
 return ts
def before(i):return {tnames[a] for a in passed(i)}
def ids(fn):return [i for i in order if fn(i)]
def diff(fn):
 return [ids(lambda i:chk(i,fn(i))) for chk in [lambda i,t:set(original(i))!=set(t),lambda i,t:head(i,original(i))!=head(i,t),lambda i,t:actual(i)!=head(i,t)]]
if __name__=='__main__':
 for i in order:
  t=trial(i);o=original(i);b=trial(i,False)
  print(i,short(i),actual(i),'→',head(i,b),'→',head(i,t),'  ',[(k,round(q['pts'],2),q.get('b',''),q.get('reg','')) for k,q in t.items()])
  if before(i)!=newtraits(i):print('   +',newtraits(i)-before(i),'-',before(i)-newtraits(i))
 for f in [lambda i:trial(i,False),trial]:print('change',diff(f))
 print('T',ids(lambda i:before(i)!=newtraits(i)))
