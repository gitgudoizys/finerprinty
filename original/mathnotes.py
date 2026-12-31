from study import *
from notes import notes
checks=json.load(open('keep.json'))
def proof(s,q):
 x=s['scores'];n=len(x);M,S,A,O,C,E,r,G,k=[s[t] for t in ['M','S','A','O','C','E','r','G','k']]
 a=q['id'];b=q['b'];cs=[]
 def add(title,desc,v,lo=None,hi=None,dec=False):
  c=v if lo==None else (down if dec else up)(v,lo,hi)
  if lo==None:scale='direct'
  else:scale=f'{fmt(hi) if dec else fmt(lo)} → {fmt(lo) if dec else fmt(hi)}'
  cs.append((title,desc,v,scale,c))
 if 1<=a<=4:
  first=abs(O-C);last=abs(C-E)
  lead=f'The opening, middle and end average {fmt(O)}, {fmt(C)} and {fmt(E)}. The changes cover {perc(first/G)} and {perc(last/G)} of the gap, both ≥15%. The signed correlation is {fmt(r)}. It clears the 0.45 magnitude requirement and no jump into a plateau rules it out. '+('Gentle needs 0.75–1.33.' if a<=2 else 'The gap exceeds 1.33.')
  add('Magnitude','g, the absolute difference between ending and opening means',G,.75,3)
  add('Linearity','Absolute correlation of score with episode number, |r|',abs(r),.45,1)
  add('Distribution',f'Twice the smaller change ({fmt(min(first,last))}) divided by the full gap',s['dist'])
 elif 5<=a<=8:
  z=s['splits'][b-2];u,v,j,d,g,p,fit,A0=[z[t] for t in ['u','v','j','d','g','p','fit','A0']]
  med=median(x[max(0,b-3):b])
  timing={5:'before two thirds',6:'at or after two thirds',7:'within the first third',8:'after the first third'}[a]
  test={5:f'Jump ≥0.75 and median lift ≥0.50. Ending mean {fmt(E)} clears {fmt(u+.5)}.',6:f'Completed ending {fmt(E)} beats both opening {fmt(O)} and middle {fmt(C)} by ≥0.75.',7:f'Opening {fmt(O)} beats middle {fmt(C)} and ending {fmt(E)} by ≥0.75.',8:'Immediate drop ≥1.25 and drop from the recent median ≥0.50.'}[a]
  sign=1 if a in (5,6) else -1
  lead=f'After {ep(b)} ({timing}), the means move from {fmt(u)} to {fmt(v)} (required gap ≥{"1.25" if a==8 else "1.00"}). The score moves from {fmt(x[b-1])} to {fmt(x[b])}. Its directed jump j is {fmt(j)} and change d from the recent median of {fmt(med)} is {fmt(d)}. {test}'
  lead+=f' Supporters on the first side ({"≤" if sign==1 else "≥"}{fmt(v-sign*.5)}) number {z["left"]}/{b}, and on the second ({"≥" if sign==1 else "≤"}{fmt(u+sign*.5)}) {z["right"]}/{n-b}. Each side needs ≥2 and ≥50%'+(', with ≥⅔ of the lower tail.' if sign<0 else '.')
  add('Gap','g, the absolute difference between the means before and after the break',g,1.25 if a==8 else 1,3 if a==8 else 2.75)
  if a in [5,8]:add('Jump','j, the one-episode '+('rise' if a==5 else 'drop')+' across the boundary',j,.75 if a==5 else 1.25,3 if a==5 else 3.5)
  if a==6:add('End contrast','Smaller lead of the ending over opening and middle',E-max(O,C),.75,2.5)
  if a==7:add('Opening contrast','Smaller lead of the opening over middle and ending',O-max(E,C),.75,2.5)
  if a==8:add('Median drop','d, fall from the median of the last two or three earlier scores',d,.5,3)
  add('Persistence','p, the smaller of the two supporting fractions',p,.5,1)
  if a==8:
   add('Surprise',f'Smaller of j and d minus typical pre-break move A₀ ({fmt(A0)})',min(j,d)-A0,0,2)
   lead+=f' The split explains {perc(fit)} of score variation. A08 gives fit no weight.'
  else:add('Fit','Fraction of squared variation explained by the two group means',fit)
 elif a==10:
  levels=q['levels'];L=max(2,math.ceil(.16*n));F=max([r*r]+[z['fit'] for z in s['splits'] if L<=z['b']<=n-L])
  seq=[];prev=0;err=0
  for b1,m,dev in levels:
   seq.append(f'{ran(prev+1,b1)} mean {fmt(m,4)}, spread {fmt(dev)}');err+=(b1-prev)*dev**2;prev=b1
  R=1-err/n/S**2;steps=moves([q[1] for q in levels])
  lead='. '.join(seq)+f'. Each level lasts ≥{L} episodes with spread ≤0.80. The rises are {fmt(steps[0])} and {fmt(steps[1])}, both ≥1.25. The levels explain {perc(R)} of variation (R), versus {perc(F)} for the better of a line and one break (F). Removing ≥40% of remaining error or gaining ≥10 percentage points is sufficient.'
  add('Fit gain','Share of remaining squared error removed, (R−F)/(1−F)',(R-F)/(1-F),0,1)
  add('Step size','Smallest rise between neighboring level means',min(steps),1.25,2.5)
  add('Stability','Largest within-level population standard deviation',max(q[2] for q in levels),0,.8,True)
  add('Consistency','Smallest rise divided by the largest rise',min(steps)/max(steps))
 elif a in [13,14,15]:
  K,groups,allp=peaks(x);pp=q['peaks'];top=pp[:2] if a==14 else pp
  lead=f'The floor is the lower of 7.50 and the median, here {fmt(K)}. A streak needs ≥2 consecutive scores strictly above it, mean ≥{fmt(M+.75)} and surplus ≥1.50 (sum of excess above the floor). '
  lead+=' · '.join(f'{peaklabel(p)} mean {fmt(p[2])}, surplus {fmt(p[3])}' for p in sorted(top))+'. '
  if a==13:
   i,j,m,sur,mx=top[0];lead+=f'This interior streak clears the stronger edge ({fmt(max(O,E))}) by ≥0.60. No independent runner-up survives.'
   add('Height','Streak mean minus whole-run mean',m-M,.75,2.5)
   add('Edge contrast','Streak mean minus the stronger opening or ending',m-max(O,E),.6,2.5)
   add('Exclusivity','One minus rival surplus / top surplus, full credit without a rival',1)
   add('Outside stability','Population spread of scores outside the streak',sd(x[:i]+x[j:]),.5,1.75,True)
  if a==14:
   l,h=sorted(top);w=min(l[2],h[2]);val=mean(x[l[1]:h[0]]);outside=x[:l[0]]+x[l[1]:h[0]]+x[h[1]:]
   lead+=f'The valley averages {fmt(val)}, at least 1 below the weaker peak. '+(f'Third streak {peaklabel(pp[2])} averages {fmt(pp[2][2])} with {fmt(pp[2][3])} surplus.' if len(pp)>2 else 'No third independent peak survives.')
   add('Valley','Weaker peak mean minus the intervening valley mean',w-val,1,3)
   add('Balance','Absolute difference between peak means',abs(l[2]-h[2]),0,2,True)
   add('Height','Weaker peak mean minus season mean',w-M,.75,2)
   if len(pp)>2:add('Streak exclusivity','Weaker peak mean minus third streak mean',w-pp[2][2],0,1.5)
   else:add('Streak exclusivity','Full credit because there is no third independent streak',1)
   add('Single-score gap',f'Lower peak maximum minus best outside score ({fmt(max(outside))})',min(l[4],h[4])-max(outside),0,.75)
   add('Duration',f'Both peaks together cover {n-len(outside)} of {n} scores',(n-len(outside))/n,.10,.50)
  if a==15:
   ps=sorted(top);w=min(allp[:2],key=lambda v:v[2])
   lead+=f'A third must reach mean {fmt(w[2]-.5)} and surplus {fmt(w[3]/2)} relative to the weaker leading peak. Each separating valley is ≥1 below its weaker neighbor.'
   add('Count','Number of independent competitive peaks',len(ps),2,5)
   add('Prominence','Median peak average minus the season mean',median(p[2] for p in ps)-M,.75,2)
   add('Separation','Mean valley depth below the lower adjacent peak mean',mean([min(p[2],q1[2])-mean(x[p[1]:q1[0]]) for p,q1 in zip(ps,ps[1:])]),1,3)
   add('Coverage','Share of scores in the selected peaks',sum(p[1]-p[0] for p in ps)/n,.15,.6)
 elif a==18:
  low=min(O,E)-.75;count=sum(v<=low+eps for v in x[k:-k])
  lead=f'Opening {fmt(O)} and ending {fmt(E)} both beat the middle ({fmt(C)}) by at least 0.75. Of {n-2*k} middle scores, {count} are at or below {fmt(low)}, at least 0.75 below the weaker edge. Two are enough. Neither an isolated low nor a sustained U takes priority.'
  add('Depth','Weaker edge mean minus the middle mean',min(O,E)-C,.75,3)
  add('Balance','Absolute difference between opening and ending means',abs(O-E),0,2,True)
  add('Breadth','Fraction of middle scores at least 0.75 below the weaker edge',count/(n-2*k))
 elif a==19:
  tot,rev,rate,cov,sev,speed=beats(x)
  lead=f'{tot} of {n-1} moves are at least 0.75 in size (need ≥60%). They change direction {rev} times in {tot-1} opportunities (need ≥3 turns and ≥55%). Average absolute move {fmt(A)} exceeds 1.14. A leg combines consecutive retained moves in one direction. Small moves add elapsed time only.'
  add('Frequency','Turns divided by transitions between retained moves',rate,.55,1)
  add('Severity','Mean smaller leg amplitude at each turn, capped at 3 per turn',sev,.75,3)
  add('Speed','Mean of 1 divided by the longer adjacent leg duration at each turn',speed)
  add('Coverage','Share of all episode changes at least 0.75 in size',cov)
 elif a==20:
  hits,count,parts,cl,cr=saw(x)
  lead=', '.join(parts)+f'. Each cycle contains ≥2 successive rises of ≥0.50 and an immediate fall ≥1.25. The {count} cycles cover {hits} distinct episodes. At least two cycles covering one third of the run are required.'
  add('Coverage','Share of episodes in any cycle, counting overlaps once',hits/n)
  add('Climb','Mean cumulative gain before a crash',mean(cl),1,3)
  add('Crash','Average size of the immediate fall',mean(cr),1.25,3.5)
  add('Repetition','Number of cycles divided by score count',count/n,0,.25)
 else:raise ValueError(a)
 lo,hi,ws=rules[a];assert len(cs)==len(ws) and all(abs(p[-1]-v)<1e-8 for p,v in zip(cs,q['cs'])),(s['id'],q,cs)
 detail=[[title,desc,fmt(raw,4),scale,f'{c:.4f}',f'{w}%',f'{(hi-lo)*w*c/100:.2f}'] for (title,desc,raw,scale,c),w in zip(cs,ws)]
 other=[p for p in s['all'] if p['id']==a and p!=q]
 if other:
  lead+=' Other passing '+('breaks after ' if a!=10 else 'partition ending levels at ')+', '.join((ep(t['b']) if a!=10 else '/'.join(ep(j[0]) for j in t['levels'][:-1]))+f' ({t["pts"]:.2f})' for t in other)+'.'
 return lead,detail
if __name__=='__main__':
 for i,s in enumerate(data):
  for q in s['new']:
   if q['id']:proof(s,q)
 print(proof(data[8],data[8]['new'][3]))
