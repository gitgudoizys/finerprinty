"""Recompute the worked numerical examples in the Review 3 prose."""
import fingerprint as f
import sys

if not __debug__:
    sys.exit("Run without -O to enable the assertions.")
f.initialize(f.SNAPSHOT)
b, t = f.base(), f.review3()
by_name = {f.short(i): i for i in f.order}
def row(name):
    return f.data[by_name[name]]
def scores(name):
    return row(name)['scores']
def pts(name, label, table=t):
    return f.grade(table[by_name[name]][label])
def split(name, after):
    return row(name)['splits'][after-2]
def winner(name, table=t):
    i = by_name[name]
    return f.head(i,table[i])
def names(indexes):
    return [f.short(i) for i in indexes]

# Q1–3. Separate floor, height and exclusivity. Check the single Late Fade.
assert f.outside_penalty(9,8)==3
assert pts('Healing Magic S1','Double Peak')=='68.04'
assert pts('Healing Magic S1','Double Peak',f.review3(zero=False))=='83.04'
assert pts('Healing Magic S1','False Dawn')=='80.09'
assert pts('Haruhi Suzumiya S2','Shooting Star')=='89.60'
h='Haruhi Suzumiya S1'
x=scores(h)
m=f.mean(x)
height=f.mean(x[2:6])-m
assert f.median(x)==6.25 and round(m,4)==6.3036 and round(m+.75,4)==7.0536
assert round(height-.75,4)==.6964 and round(100*(height-.75)/1.75,1)==39.8
assert round(15*(height-.75)/1.75,2)==5.97
assert names([i for i in f.order if 'Late Fade' in t[i]])==[h]
assert pts(h,'Late Fade')=='64.86' and t[by_name[h]]['Late Fade']['b']==10
q=split(h,10)
assert (q['u'],q['v'],round(q['g'],2),q['left'],q['right'])==(6.775,5.125,1.65,9,3)
assert t[by_name[h]]['The Collapse']['b']==8

# Q4–6. Collapse and priority.
g='Goblin Slayer S2'
assert 'The Collapse' not in t[by_name[g]]
for k,avg,limit in [(7,5.95,7.214),(9,5.917,6.833)]:
    q=split(g,k)
    assert round(q['v'],3)==avg and round(q['u']-.5,3)==limit
    assert f.cuts(row(g),q)[:2]==(True,True)
assert list(t[by_name[g]])[:3]==['False Dawn','Death Throes','Heart Monitor']
assert [pts(g,k) for k in list(t[by_name[g]])[:3]]==['91.42','81.88','83.70']
assert [pts('Dandadan S1',k) for k in ('The Collapse','Heart Monitor')]==['90.00','89.78']
for season,a,hp in [(2,'84.83','81.34'),(3,'72.55','65.35')]:
    name='Naruto S'+str(season)
    assert [pts(name,k) for k in ('Sawtooth','Heart Monitor')]==[a,hp]
assert not f.wins(f.review3(priority=0),t)
stairs='In/Spectre S2'
assert names([i for i in f.order if 'Staircase' in t[i]])==[stairs]
assert pts(stairs,'Staircase')=='78.19'
assert [f.F(m) for _,m,_ in t[by_name[stairs]]['Staircase']['levels']]==['4.125','6.417','8.063']

# Q7–8. Landmine and peak-length alternatives.
assert not any('The Landmine' in r for r in t.values())
assert names([i for i in f.order if f.legacy_land(f.data[i]['scores'],True)])==[
    'Haruhi Suzumiya Movie 1','Log Horizon S1','Vatican Miracle Examiner S1']
x=scores('Log Horizon S1')
y=x[:21]+x[23:]
assert x[21:23]==[2.75,2.25] and round(f.sd(y),3)==.811 and f.median(y)-x[23]==1.5
for name,k,gap,sep in [('Next Senki Ehrgeiz S1',4,1.75,.25),('Vatican Miracle Examiner S1',8,2,1.25)]:
    x=scores(name)
    y=x[:k-1]+x[k:]
    assert (f.median(y)-x[k-1],min(y)-x[k-1])==(gap,sep)
assert f.review3('8% / 2')[by_name['Log Horizon S2']]['Double Peak']['reg']=='E01–E03 + E22–E23'
x=scores('Wistoria: Wand and Sword S1')
assert f.mean(x[:2])==7.125 and sum(x[:2])-2*f.median(x)==1.75
assert f.review3('8%')[by_name['Wistoria: Wand and Sword S1']]['Double Peak']['reg']=='E01–E02 + E07'

# Q9–12. Specific groups, splits and edge choices.
name='Naruto S1'
x=scores(name)
assert x[11:19]==[9,8,7.75,9,10,10,10,10] and x[25]==6.5
assert f.review3('8%')[by_name[name]]['Double Peak']['reg']=='E12–E19 + E27–E29'
assert f.cuts(row(name),split(name,29))[:2]==(True,False)
assert f.cuts(row(name),split(name,30))[:2]==(True,True)
assert [round(split(name,29)[k],3) for k in ('u','v')]==[7.586,6.208]
assert round(split(name,30)['u']-.5,3)==7.042
name='Next Senki Ehrgeiz S1'
x=scores(name)
for start,avg,gap in [(5,7.8125,.229),(6,8,.875)]:
    assert f.mean(x[start:start+4])==avg
    assert round(avg-max(f.mean(x[:start]),f.mean(x[start+4:])),3)==gap
assert x[6]-x[5]==0 and x[9]-x[10]==.5 and pts(name,'Singular Peak')=='43.35'
assert f.review3(edge=.25)==t
x=scores('Oregairu S2')
assert f.mean(x)==7.875 and f.mean(x[1:4])==8.5 and f.mean(x[5:9])==8.9375
assert sum(x[1:4])-3*7.5==3 and f.mean(x[1:4])-x[4]==1.25
name='Spice and Wolf S2'
x=scores(name)
assert f.mean(x[:2])==6.5 and f.mean(x[2:])==7.5 and x[7:9]==[6,6]
assert f.grade(f.original(by_name[name])['Second Wind'])=='60.80'
assert all('Second Wind' not in f.trial(by_name[name],**kw) for kw in [dict(wind=.14),dict(hold=False)])
assert 'Second Wind' in f.trial(by_name[name],wind=.14,hold=False)

# Q13–15. Quiet halves, the Vampire opening and static HTML.
x=scores('Nabari no Ou S1')
assert [round(f.movement(a),3) for a in [x[:13],x[13:]]]==[1.583,.646]
fees={f.short(i):round(d['Heart Monitor']['fee'],2) for i,d in t.items()
      if d.get('Heart Monitor',{}).get('fee',0)>0}
assert fees=={'Meiji Gekken S1':.89,'Nabari no Ou S1':2.17,'Oregairu S1':.25}
assert not f.wins(t,f.review3(quiet=False))
x=scores('The Vampire Dies S1')
assert f.median(x)==6.375 and f.mean(x[:2])==7 and sum(x[:2])-2*f.median(x)==1.25
assert x[0]-f.median(x)==1.125
for p in (f.Path(__file__).parent/'reference').glob('*.html'):
    assert '<script' not in p.read_text(encoding='utf-8').lower()
print('Review 3 worked examples passed.')
