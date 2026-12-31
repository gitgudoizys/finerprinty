from statistics import mean as avg,pstdev as sd,median
import math,json,itertools
def mean(x):return sum(x)/len(x)
def moves(x):return [v-u for u,v in zip(x,x[1:])]
def movement(x):return mean(list(map(abs,moves(x))))
def corr(x):
 n=len(x)
 return sum((i-(n-1)/2)*v for i,v in enumerate(x))/(n*math.sqrt((n*n-1)/12)*sd(x)) if sd(x)>0 else 0
def up(x,a,b):return min(1,max(0,(x-a)/(b-a)))
def down(x,a,b):return 1-up(x,a,b)
names=['','Gentle Rise','Gentle Fade','Slow Burn','Long Goodbye','Second Wind','Late Bloomer','False Dawn','The Collapse','Late Fade','Staircase','Reverse Staircase','Final Boss','Shooting Star','Twin Peaks','Mountain Range','The Landmine','The Phoenix','Midseason Abyss','Heart Monitor','Sawtooth','Fortress','Flatline','Strong Run','Mixed run']
rules=[None]+[(35,85,[45,35,20])]*4+[(50,95,[30,20,25,25])]+[(50,95,[30,25,30,15])]*2+[(50,95,[25,15,20,25,15]),(45,90,[35,30,20,15])]+[(55,100,[35,30,25,10])]*2+[(50,100,[45,30,25]),(45,95,[30,20,30,20]),(50,100,[25,20,15,20,10,10]),(50,95,[20,30,30,20]),(50,100,[35,30,20,15]),(50,100,[30,25,25,20]),(45,95,[45,25,30]),(45,100,[30,35,15,20]),(50,100,[35,20,25,20])]+[(45,90,[50,25,25])]*2
rows=[s for s in json.load(open('old.json')) if s['n']>=6]
eps=1e-10
def calc(x,full=True,mode='',verbose=False):
 n=len(x);M=mean(x);S=sd(x);A=movement(x);r=corr(x);k=max(2,int(n/4+.5));O=mean(x[:k]);E=mean(x[-k:]);C=mean(x[k:-k])
 G=abs(E-O);sign=1 if E>O else -1;sst=S*S*n
 matches=[];splits=[]
 def add(id,cs,qty=n,b=0,**kw):
  l,h,w=rules[id];assert len(w)==len(cs) and sum(w)==100 and all(-eps<=c<=1+eps for c in cs)
  pts=l+(h-l)*sum(v*u for v,u in zip(w,cs))/100
  matches.append(dict(id=id,name=names[id],pts=pts,cs=cs,qty=qty,b=b,**kw))
 for b in range(2,n-1):
  a=x[:b];z=x[b:];u=mean(a);v=mean(z);g=abs(v-u);s=1 if v>u else -1
  j=s*(z[0]-a[-1]);d=s*(z[0]-median(a[-3:]));A0=movement(a)
  fit=b*(n-b)*g*g/n/sst if sst else 0
  t=(len(z)+(1 if mode=='ceil' else 0))//2
  flat=len(z)>=4 and abs(mean(z[:t])-mean(z[t:]))<.25-eps
  left=sum(s*(v-y)>=.5-eps for y in a);right=sum(s*(y-u)>=.5-eps for y in z)
  p=min(left/b,right/(n-b));ok=min(left,right)>=2 and p>=.5 and (s==1 or right*3>=2*(n-b) or (mode=='relax' and 3*b<2*n))
  splits.append(dict(b=b,u=u,v=v,g=g,j=j,d=d,A0=A0,fit=fit,flat=flat,left=left,right=right,p=p,ok=ok,s=s))
 best=max(splits,key=lambda y:y['fit'])
 veto=[q['b'] for q in splits if q['s']==sign and q['flat'] and q['fit']-r*r>=.1-eps and (mode!='best' or q==best) and (mode!='abrupt' or q['j']>=.75 and q['d']>=.5)]
 dist=2*min(abs(C-O),abs(E-C))/G if G else 0
 tr=G>=.75-eps and min(sign*(C-O),sign*(E-C))>=.15*G-eps and sign*r>=.45-eps
 if tr and (not veto or mode=='noveto'):
  add(1+int(sign<0)+2*int(G>(4/3 if mode=='third' else 1.33)+eps),[up(G,.75,3),up(abs(r),.45,1),dist])
 for q in splits:
  b=q['b'];p=q['p'];g=q['g'];j=q['j'];d=q['d'];A0=q['A0'];fit=q['fit'];s=q['s'];u=q['u']
  if not q['ok'] or (mode!='loose' and (j<0 or d<0)):continue
  P=up(p,.5,1);gap=up(g,1,2.75);big=up(g,1.25,3);qty=q['left']+q['right']
  if s==1 and g>=1-eps:
   if 3*b<2*n and j>=.75 and d>=.5 and E>=u+.5-eps:add(5,[gap,up(j,.75,3),P,fit],qty,b)
   if 3*b>=2*n and E-max(O,C)>=.75-eps:add(6,[gap,up(E-max(O,C),.75,2.5),P,fit],qty,b)
  if s==-1:
   if 3*b<=n and g>=1-eps and O-max(E,C)>=.75-eps:add(7,[gap,up(O-max(E,C),.75,2.5),P,fit],qty,b)
   if g>=1.25-eps:
    if 3*b>n and j>=1.25 and d>=.5:add(8,[big,up(j,1.25,3.5),up(d,.5,3),P,up(min(j,d)-A0,0,2)],qty,b)
    if 3*b>=2*n and C>=O-.5-eps and C-E>=.75-eps:add(9,[big,P,down(abs(O-C),0,1.25),fit],qty,b)
 drops=[q['b'] for q in matches if q['id']==8 and (3*q['b']>=2*n or mode=='all8')]
 suppressed=[q for q in matches if q['id']==9 and drops and (mode!='same' or q['b'] in drops)]
 matches=[q for q in matches if q not in suppressed]
 if full:other(x,n,k,O,C,E,M,S,A,r,sst,splits,add,mode)
 matches.sort(key=lambda y:(-y['pts'],-y['qty'],y['id'],y['b']))
 top={}; 
 for y in matches:top.setdefault(y['id'],y)
 if not top:top[0]=dict(id=0,name=names[23 if M>=8 and sum(v>=8 for v in x)>=.8*n else 24],pts=0,b=0)
 return dict(M=M,S=S,A=A,r=r,k=k,O=O,C=C,E=E,G=G,dist=dist,tr=tr,veto=veto,splits=splits,new=list(top.values()),all=matches,sup=suppressed)
if __name__=='__main__':
 for row in rows:
  v=calc(row['scores'],False); print(row['id'][:23].ljust(24),*(f"{v[z]:5.2f}" for z in ['O','C','E','G','r']), 'veto'+str(v['veto']) if v['tr'] and v['veto'] else '',*[f"{p['id']}@{p['b']}={p['pts']:.2f}" for p in v['new'] if p['id']], 'sup' if v['sup'] else '')
def other(x,n,k,O,C,E,M,S,A,r,sst,splits,add,mode):
 L=max(2,math.ceil(.16*n))
 F=max([r*r]+[q['fit'] for q in splits if L<=q['b']<=n-L])
 def steps(i,levels,delta,ss,sgn):
  for b in range(i+L,n+1):
   if n-L<b<n:continue
   t=x[i:b];m=mean(t);dev=sd(t)
   if dev>.8+eps:continue
   diff=m-levels[-1][1] if levels else 0
   if levels and (abs(diff)<1.25-eps or sgn*diff<0):continue
   nl=levels+[(b,m,dev)];ds=delta+([abs(diff)] if levels else []);err=ss+len(t)*dev**2
   if b<n:steps(b,nl,ds,err,diff)
   elif len(nl)>=3:
    R=1-err/sst;imp=(R-F)/(1-F)
    if R-F>=.1-eps or imp>=.4-eps:add(10 if diff>0 else 11,[up(imp,0,1),up(min(ds),1.25,2.5),down(max(y[2] for y in nl),0,.8),min(ds)/max(ds)],levels=nl)
 if F<1-eps and S>0:steps(0,[],[],0,0)
 a=movement(x[:-1]);v=x[-1]-max(x[:-1]);lift=x[-1]-mean(x[:-1])
 if lift>1.55+eps and v>max(.75,1.25*a)+eps:add(12,[up(v,.75,3),up(lift,1.55,4),up(v-1.25*a,0,2)])
 K=min(7.5,median(x));groups=[];i=0
 while i<n:
  if x[i]<=K:i+=1;continue
  j=i+1
  while j<n and x[j]>K:j+=1
  t=x[i:j];sur=sum(t)-len(t)*K
  if len(t)>=2 and mean(t)>=M+.75-eps and sur>=1.5-eps:groups.append((i,j,mean(t),sur,max(t)))
  i=j
 def valley(p,q):
  l,h=sorted([p,q]);return min(l[2],h[2])-mean(x[l[1]:h[0]])
 peaks=[]
 for p in sorted(groups,key=lambda q:-q[3]):
  prior=[q for q in peaks if q[0]<p[0]];after=[q for q in peaks if q[0]>p[0]]
  if (not prior or valley(p,max(prior))>=1-eps) and (not after or valley(p,min(after))>=1-eps):peaks.append(p)
 if len(peaks)==1:
  i,j,m,su,mx=peaks[0]
  if i>0 and j<n and m-max(O,E)>=.60-eps:
   add(13,[up(m-M,.75,2.5),up(m-max(O,E),.6,2.5),1,down(sd(x[:i]+x[j:]),.5,1.75)],j-i,peaks=peaks)
 if len(peaks)>=2:
  l,h=sorted(peaks[:2]);weak=min(peaks[:2],key=lambda y:y[2]);w=weak[2]
  rivals=[p for p in peaks[2:] if p[2]>=w-.5-eps and p[3]>=weak[3]/2-eps]
  if rivals:
   ps=sorted([l,h]+rivals);qty=sum(q[1]-q[0] for q in ps)
   add(15,[up(len(ps),2,5),up(median(q[2] for q in ps)-M,.75,2),up(mean([valley(p,q) for p,q in zip(ps,ps[1:])]),1,3),up(qty/n,.15,.60)],qty,peaks=ps)
  elif (l[0]>0 or h[1]<n) and valley(l,h)>=1-eps:
   outside=x[:l[0]]+x[l[1]:h[0]]+x[h[1]:];qty=n-len(outside)
   add(14,[up(valley(l,h),1,3),down(abs(l[2]-h[2]),0,2),up(w-M,.75,2),1 if len(peaks)==2 else up(w-peaks[2][2],0,1.5),up(min(l[4],h[4])-max(outside),0,.75),up(qty/n,.1,.5)],qty,peaks=peaks)
 i=x.index(min(x));t=x[:i]+x[i+1:];m=median(t);defi=m-x[i];gap=min(t)-x[i];land=pho=False
 if i and i<n-1 and sd(t)<=.75+eps and defi>=2.5-eps and gap>=1.5-eps:
  dev=max(abs(x[i-1]-m),abs(x[i+1]-m))
  if dev<=1+eps:
   add(16,[up(defi,2.5,5),down(sd(t),0,.75),up(gap,1.5,4),down(dev,0,1)]);land=True
 dep=min(O,E)-C
 if dep>=.75-eps:
  m,i=min(((x[i-1]+x[i])/2,i) for i in range(k+1,n-k))
  a=x[:i];z=x[i:];d=min(O,E)-m
  if abs(a[-1]-z[0])<=.75 and d>=1.5-eps and E>=O-1-eps and sum(y<=-.5 for y in moves(a))>=2 and sum(y>=.5 for y in moves(z))>=2 and corr(a)<=-.70+eps and corr(z)>=.70-eps:
   add(17,[up(d,1.5,4),up(-corr(a),.7,1),up(corr(z),.7,1),up(E-O,-1,0)]);pho=True
  count=sum(v<=min(O,E)-.75+eps for v in x[k:-k])
  if count>=2 and not land and not pho:add(18,[up(dep,.75,3),down(abs(O-E),0,2),count/(n-2*k)],count)
 ds=moves(x);leg=[];tot=0;last=-1
 for i,y in enumerate(ds):
  if abs(y)<.75:continue
  tot+=1
  if leg and y*leg[-1][0]>0:leg[-1][0]+=y;leg[-1][1]+=i-last
  else:leg.append([y,1 if mode=='speed' else i-last])
  last=i
 rev=len(leg)-1;rate=rev/max(1,(n-2 if mode=='denom' else tot-1));cov=tot/(n-1)
 if rev>=3 and rate>=.55-eps and cov>=.60-eps and A>1.14+eps:
  sev=mean([min(3,abs(a[0]),abs(b[0])) for a,b in zip(leg,leg[1:])]);speed=mean([1/max(a[1],b[1]) for a,b in zip(leg,leg[1:])])
  add(19,[up(rate,.55,1),up(sev,.75,3),speed,cov],tot,rev=rev,rate=rate)
 hits=set();climb=[];crash=[]
 for i,y in enumerate(ds):
  if y> -1.25:continue
  j=i
  while j and ds[j-1]>=.5:j-=1
  if i-j>=2:hits.update(range(j,i+2));climb.append(x[i]-x[j]);crash.append(-y)
 if len(climb)>=2 and 3*len(hits)>=n:add(20,[len(hits)/n,up(mean(climb),1,3),up(mean(crash),1.25,3.5),up(len(climb)/n,0,.25)],len(hits))
 if S<.52-eps or (M>=7.75-eps and min(x)>=M-1-eps and A<=.73+eps):add(21 if M>=7.75 else 22,[down(S,0,.75),down(A,0,.95),down(M-min(x),0,1.5)])
