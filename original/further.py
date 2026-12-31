from preview import *
def listi(inds):return ', '.join(short(i) for i in inds) or 'None'
def anychange(i):return set(trial(i))!=set(original(i)) or head(i,trial(i))!=head(i,original(i)) or before(i)!=newtraits(i)
def more():
 for z in [lambda i:trial(i,False),trial]:
  for v in diff(z):print(len(v),listi(v))
 print('T',listi(ids(lambda i:before(i)!=newtraits(i))))
 print('all',len(ids(anychange)),len({data[i]['title'] for i in ids(anychange)}),listi(ids(lambda i:not anychange(i))))
 for i in order:
  t=trial(i);o=original(i);print(i,short(i), '·', head(i,o),'→',head(i,t), ' '.join(q+' '+fmt(m['pts'],2) for q,m in t.items()),'+',set(t)-set(o),'-',set(o)-set(t))
 print('trait total',sum(len(newtraits(i)) for i in order))
 print('F',[(short(i),head(i,trial(i))) for i in order if not trial(i)])
 for nm in sorted({v for i in order for v in newtraits(i)|before(i)}):
  adds=ids(lambda i:nm in newtraits(i)-before(i));los=ids(lambda i:nm in before(i)-newtraits(i))
  print(nm,'+',listi(adds),'-',listi(los))
if __name__=='__main__':more()
