from comments import *
from functools import lru_cache
@lru_cache(None)
def runset(length='12%',neg=True,cut=True,edge=.5,quiet=True,priority=5,zero=True):
 L={'12%':'max(2,math.ceil(.12*n))','8%':'max(1,math.ceil(.08*n))','8% / 2':'max(2,math.ceil(.08*n))','2 eps':'2','1 ep':'1'}[length]
 peaksrc='def findpeaks(x,n,M,O,E,add):\n'+source.replace('max(2,math.ceil(.12*n))',L)
 starsrc=inspect.getsource(star)
 if edge:starsrc=starsrc.replace('  cover=',f'  if min(x[i]-x[i-1],x[j-1]-x[j])<{edge}-eps:continue\n  cover=')
 expr=inspect.getsource(trial)
 if neg:
  expr=expr[:expr.index('  rivals=')]+'''  weak=min(x[j] for j in hi)
  top=max(v for j,v in enumerate(x) if j not in hi)
  rivals=[j+1 for j,v in enumerate(x) if j not in hi and v>=weak-1-eps]
  deduction=0 if top<weak-1-eps else 3+12*up(top,weak-1,weak)
  exclusion=(15 if a==13 else (10*cs[3]+5*cs[4]) if a==14 else 0) if zero else 0
  fees=deduction+10*(len(hi)*2>n)+exclusion
  out.append(dict(id=a,qty=qty,pts=pts-fees,raw=pts,**kw,reg=' + '.join(peaklabel(p) for p in sorted(ps)),rivals=rivals,weak=weak,top=top,deduction=deduction,exclusion=exclusion))
'''+expr[expr.index(' findpeaks(x,n,'):]
 if cut:expr=expr.replace('if riv:', 'if False:')
 if quiet:expr=expr.replace('   if a==18 and ab:', '''   if a==19:
    low=min(movement(x[:n//2]),movement(x[n//2:]))
    fee=5*down(low,0,1.14)
    q.update(low=low,fee=fee,pts=q['pts']-fee)
   if a==18 and ab:''')
 if priority:expr=expr[:expr.index(' if full and stair')]+''' if 'Heart Monitor' in uniq:
  hm=uniq['Heart Monitor']
  near=[k for k in ['Sawtooth','Death Throes'] if k in uniq and hm['pts']-priority-eps<=uniq[k]['pts']<hm['pts']]
  if near:
   first=max(near,key=lambda k:uniq[k]['pts'])
   seq=list(uniq);seq.remove(first);seq.insert(seq.index('Heart Monitor'),first)
   uniq={k:uniq[k] for k in seq}
 if 'Staircase' in uniq:uniq={'Staircase':uniq['Staircase'],**uniq}
 return uniq
'''
 env=dict(globals(),priority=priority,zero=zero)
 exec(peaksrc+'\n'+starsrc+'\n'+expr,env)
 return {i:env['trial'](i) for i in order}
def base():return {i:trial(i) for i in order}
def wins(t,b):return [i for i in order if head(i,t[i])!=head(i,b[i])]
def changed(t,b):return [i for i in order if t[i].keys()!=b[i].keys()]
def scores(t,b):return [i for i in order if t[i].keys()!=b[i].keys() or any(abs(t[i][k]['pts']-v['pts'])>1e-7 for k,v in b[i].items())]
def summary(t,b):
 print('wins',[(short(i),head(i,b[i]),head(i,t[i])) for i in wins(t,b)],'match',listi(changed(t,b)),'strength or match',len(scores(t,b)))
def show(t,i):return ' / '.join(f"{k} {v['pts']:.2f} {v.get('reg','')}" for k,v in t[i].items()) or head(i,t[i])
if __name__=='__main__':
 b=base();t=runset()
 summary(t,b)
 for i in order:
  if i in scores(t,b) or i in [22,3,14,11]:print(i,short(i),show(t,i))
 for length in ['8%','8% / 2','2 eps','1 ep']:
  z=runset(length)
  print(length);summary(z,t)
  for i in [36,33,14]:print(i,show(z,i))
 for arg in [dict(quiet=False),dict(cut=False),dict(neg=False),dict(edge=0),dict(priority=0),dict(zero=False),dict(edge=.25)]:
  print(arg);summary(runset(**arg),t)
 for i in order:
  if 'Shooting Star' in b[i]:
   x=data[i]['scores'];q=b[i]['Shooting Star'];a=int(q['reg'][1:3])-1;v=a+q['qty'];print(short(i),x[a]-x[a-1],x[v-1]-x[v],t[i].get('Shooting Star',{}).get('reg'))
