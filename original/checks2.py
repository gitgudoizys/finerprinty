from further import *
from collections import Counter
assert [goodclimb(moves(t)) for t in [[4,4.75,4.75,5.5],[4,4.75,5.5],[4,4.75,5,5.75],[4,4.75,5],[4,4.75,4.5,5.75]]]==[True,True,True,False,False]
assert all(len([q for q in s['new'] if q['id']])==len(original(i)) for i,s in enumerate(data))
assert len(data)==39
allchecks=[]
for i,s in enumerate(data):
 base=trial(i);h=head(i,base);wins=Counter();tm=Counter()
 for j,y in enumerate(s['scores']):
  for delta in [.25,-.25]:
   if not 0<=y+delta<=10:continue
   x=s['scores'][:];x[j]+=delta
   data[i]=dict(s,**calc(x),scores=x)
   prev=results[i];results[i]=dict(prev);results[i][15]=('Yes' if death(x,s['k'])[0] else 'No','')
   u=trial(i);wins[head(i,u)]+=1;tm.update(list(u))
   data[i]=s;results[i]=prev
 allchecks.append(dict(wins=wins,kept=tm,flips=sum(wins.values())-wins[h],total=sum(wins.values())))
 if allchecks[-1]['flips']:print(i,short(i),wins)
print('flips',sum(t['flips'] for t in allchecks),sum(t['total'] for t in allchecks))
json.dump(allchecks,open('rob2.json','w'))
