from review3 import *
from pathlib import Path
css=Path('Fingerprint-by-Show-Complete.html').read_text().split('<style>')[1].split('</style>')[0]
def e(txt):return escape(str(txt))
def dt(label,inside):return '<details><summary>'+e(label)+'</summary>'+inside+'</details>'
def par(text):return '<p>'+e(text)+'</p>'
def specific(i,k,q):
 s=data[i];x=s['scores'];n=len(x);a=q['id'];pts=q['pts']
 if a in (1,2,3,4,5,6,7,8,10,13,14,15,18,19):
  r=dict(q,b=q.get('b',0))
  if a in (13,14,15):
   zz=next(t for t in [trial(i,False)[k]]);raw=zz['raw']
   if a==13:
    l,j,m,*_=q['peaks'][0];r['cs']=[up(m-s['M'],.75,2.5),up(m-max(s['O'],s['E']),.6,2.5),1,down(sd(x[:l]+x[j:]),.5,1.75)]
   else:
    l,h=sorted(q['peaks'][:2]);u=min(l[2],h[2]);outside=x[:l[0]]+x[l[1]:h[0]]+x[h[1]:]
    r['cs']=[up(u-mean(x[l[1]:h[0]]),1,3),down(abs(l[2]-h[2]),0,2),up(u-s['M'],.75,2),1 if len(q['peaks'])==2 else up(u-q['peaks'][2][2],0,1.5),up(min(l[4],h[4])-max(outside),0,.75),up(q['qty']/n,.10,.50)]
  lead,det=proof(s,r)
  lead=lead.split(' Other passing')[0].replace('≥2 consecutive scores',f'≥{max(2,math.ceil(.12*n))} consecutive scores')
  lo,hi,ws=rules[a];base=lo+sum((hi-lo)*v*j/100 for v,j in zip(r['cs'],ws));terms=' + '.join(row[0].lower()+' '+row[-1] for row in det)
  extra=''
  if a in (13,14,15):
   extra=f' Outside scores challenging the peak within one point or higher are {concat([ep(z) for z in q["rivals"]])}. Coverage is {q["qty"]}/{n}. Deductions total {base-pts:.2f} after the floor.'
  if a==8:extra=f' The repeated-drop deduction is {base-pts:.2f} after the 50-point floor.'
  if a==3:extra=f' The later rise accounts for {(s["E"]-s["C"])/s["G"]:.1%} of the total. Add {pts-base:.2f}.'
  if a==18:extra=f' Change the depth ceiling to 2.00. This adds {pts-base:.2f}.'
  if a==19:extra=f' Keep 60% of the bonus, or {(base-45)*.6:.2f}. Average movement of {F(s["A"])} adds {22*up(s["A"],1.14,2):.2f} out of 22.'
  if a==10:extra=' The priority rule puts this above the single-lift alternatives.'
  if a==5:extra=f' This split clears the {math.ceil(n*.20)}-episode minimum. No later pair falls entirely below {F(mean(x[:q["b"]])+.5)}.'
  return par(lead)+par(f'Start at {lo}. Add {terms}. That gives {base:.2f} before adjustments.'+extra)+table(cols,det,'math')
 if a==23:
  j=int(q['reg'][1:3])-1;rest=x[:j]+x[j+q['qty']:]
  return par(f'Left average {F(q["u"])}, block {F(q["m"])}, right average {F(q["v"])}. Lead {F(q["gap"])}. Inside share beating both averages {q["cover"]:.1%}. Outside spread {F(sd(rest))}. Start at 45. Add {25*up(q["gap"],.75,2.5):.2f} for the lead, {15*q["cover"]:.2f} for that share and {10*down(sd(rest),.5,1.75):.2f} for stability.')
 if a==12:
  u=mean(x[:-1]);r=max(x[:-1])
  return par(f'Finale {x[-1]} versus earlier mean {F(u)} and record {r}. Start at 50. Add {40*up(x[-1]-u,1.55,4):.2f} for a lead of {F(x[-1]-u)}, then {10*up(x[-1]-r,0,3):.2f} for the record margin.')
 if a==20:
  cy,hits=saw2(x);size=n-sum(0<=v<=.25 for v in moves(x));hits=q['qty'];u=mean([z[2] for z in cy]);v=mean([z[3] for z in cy])
  return par(f'{len(cy)} cycles cover {hits} of {size} merged positions. Start at 50. Coverage adds {17.5*hits/size:.2f}, the average climb of {F(u)} adds {10*up(u,1,3):.2f}, the average crash of {F(v)} adds {12.5*up(v,1.25,3.5):.2f} and repetition adds {10*up(len(cy)/size,0,.25):.2f}.')+table(['Cycle','Original scores','Climb','Crash'],[[ran(j+1,l+2),', '.join(map(str,x[j:l+2])),F(z),F(d)] for j,l,z,d in cy])
 if a==9:
  b=q['b'];z=s['splits'][b-2];diff=abs(s['O']-s['C'])
  return par(f'The split after {ep(b)} lowers the average from {F(z["u"])} to {F(z["v"])}. Start at 45. The gap adds {15.75*up(z["g"],1.25,3):.2f}, the weaker side support of {z["p"]:.1%} adds {13.5*up(z["p"],.5,1):.2f}, the early difference of {F(diff)} adds {9*down(diff,0,1.25):.2f} and the fit of {z["fit"]:.1%} adds {6.75*z["fit"]:.2f}.')
 if a==24:return par(results[i][15][1]+' Start at 50. The initial drop adds 15. Shrinkage of 62.5% adds 3.75. The last midpoint is 2.75 below the opening, adding 13.125.')
 raise ValueError(k)
def trialtraits(i):
 s=data[i];x=s['scores'];M=s['M'];n=len(x);e1=eligible[i];nine=sum(z>=9 for z in x);ten=x.count(10)
 series=bytitle[s['title']];pos=next(j for j,r in enumerate(series) if r['id']==e1['id'])
 desc={j:results[i][j][1] for j in range(1,18)}
 desc[1]=f'Below {F(M-.5)} with grade A− or better. Candidates passing both tests include '+concat([ep(t['idx']+1)+' '+t['grade'] for t in e1['scenes'] if t['s']<M-.5-eps and t['grade'].startswith(('A','S'))])+'.'
 desc[4]=f'First score {x[0]} minus later mean {F(mean(x[1:]))} gives {F(x[0]-mean(x[1:]))}. Must exceed 1.50.'
 desc[9]=('No earlier installment.' if not pos else f'Previous mean {F(mean(series[pos-1]["scores"]))} minus {F(M)} gives {F(mean(series[pos-1]["scores"])-M)}. Need ≥1.')
 events=[ep(j+1) for j,v in enumerate(moves(x)) if x[j]>=M+1-eps and v<=-1.5+eps and (x[j]!=10 or x[j+1]<=mean(x[:j+1])-.5+eps)]
 desc[10]=f'Need two drops ≥1.50 starting at {F(M+1)} or more. From 10 the landing must be at or below the running mean minus 0.50. Surviving starts   '+concat(events)+'.'
 desc[12]=desc[12].replace('Needs ≥3','Needs ≥2').replace('Need ≥3','Need ≥2')
 out=[[tn(j),'Yes' if tnames[j] in newtraits(i) else 'No',desc[j]] for j in range(1,18) if j not in [14,15]]
 for v,reason in [('Your Eggcellence',f'{nine}/{n} = {nine/n:.2%} at 9+. Need >33.3%. Absolute Peak takes priority.'),('10 or bust',(f'{ten}/{nine} = {ten/nine:.2%} of 9+ episodes are 10. Need ≥49%.' if nine else 'No 9+ scores to compare.')),('Absolute Peak',f'{nine}/{n} at 9+ and {ten}/{n} at 10. Need >50% at 9+ or ≥25% at 10.')]:
  out.append([v,'Yes' if v in newtraits(i) else 'No',reason])
 return out
def chip(v):
 return '<strong class="mark '+{'Y':'ok','N':'no'}.get(v,'na')+'">'+v+'</strong>'
def voice(i):
 if i not in quotes:return '<p class="muted">No show-specific comment in the review messages.</p>'
 a='<div class="user"><b>Your original '+('note' if len(quotes[i])==1 else 'notes')+'</b>'+''.join('<blockquote>'+e(q)+'</blockquote>' for q in quotes[i])+'</div>'
 if goals[i]:
  a+='<div class="judgments">'+''.join('<span>'+chip(t)+' '+e(label)+'</span>' for t,label in goals[i])+'</div>'
 else:a+='<p class="muted">Explanation requested. No preferred winner specified.</p>'
 return a
def article(i):
 s=data[i];o=original(i);t=trial(i);r=rob[i]
 a=f'<article id="s{i}"><div class="eyebrow">{e(short(i))} &nbsp; / &nbsp; {s["n"]} scores</div><div class="heading"><h2>{e(name(i))}</h2><b>Goal met? {chip(verdict(i))}</b></div>{voice(i)}<h3>{e(label(i,o,True))} → {e(label(i,t))}</h3>'+par(cases[i])+table(showhead,showrows(i),'rank')+f'<p class="note">{e(tagtext(i))}</p><div class="scroll">{chart(i)}</div><p class="muted">Orange dashes give the opening, middle and ending means. Hover over any point for the score.</p>'+par(info(i)[0])+dt('All scores in order',par(plotdesc(s)))
 a+=dt('Trial points for each match',par('Read the scales from zero to full credit. A factor of 0.40 earns 40% of that component. The final column shows the points before the trial adjustments described above each table.')+''.join(dt(k+'   /   '+grade(q)+'   /   '+place(q),specific(i,k,q)) for k,q in t.items())) if t else par('No primary winner. The mean determines the fallback.')
 a+=dt('Trial secondary traits and fallback',table(['Trait','Trial','Reason'],trialtraits(i),'traits')+par('No fallback because a primary wins.' if t else head(i,t)+' at a mean of '+F(s['M'])+'.'))
 oldpart=''
 for q in o.values():
  lead,lines=proof(s,q);oldpart+=dt(caption(q)+'   /   '+span(q),par(lead)+par(formula(q))+table(cols,lines,'math'))
 a+=dt('Draft 1   /   All A01–A21 checks, T01–T17 and F01–F04',oldpart+dt('Why other primaries missed in Draft 1',table(['Primary','Draft 1 decision'],misses(i)))+dt('Earlier secondary traits and fallbacks',table(tcols,trows(i),'traits')+table(['Fallback','Draft 1','Reason'],frows(i),'traits')))
 a+=f'<p class="muted">The winner changes on {r["flips"]} of {r["total"]} quarter-point edits. Winners across those edits include '+e(', '.join(k+' ('+str(v)+')' for k,v in r['wins'].items()))+'.</p><div class="end"><a href="#index">All shows</a><a href="#checklist">Checklist</a></div></article>'
 return a
out=['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fingerprint review 02 · What changes by show</title><style>'+css+'''label{display:flex;align-items:baseline;gap:12px;margin:10px 0;padding:9px;background:#eff6f5;border-radius:5px;cursor:pointer}input{accent-color:#08766c;transform:scale(1.25)}label:has(:checked){color:#4a7069;background:#fff}td{min-width:72px}section,article,header{scroll-margin-top:65px}section:target{outline:1px solid #80bbb4}nav a{font-size:13px}.user{background:#eef5f5;border-left:3px solid #07645f;padding:14px 18px;margin:12px 0}.user b{color:#07645f;font-size:14px}blockquote{margin:6px 0 0;white-space:pre-line}blockquote+blockquote{border-top:1px solid #cadfdd;margin-top:10px;padding-top:10px}.heading,.judgments{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap;justify-content:space-between}.heading>b{white-space:nowrap}.judgments{justify-content:flex-start;gap:8px 22px;font-size:14px}.mark{display:inline-block;min-width:25px;text-align:center;border-radius:5px;font-size:14px;line-height:1.65;margin-right:4px}.ok{background:#d7efe5;color:#005b42}.no{background:#ffdfd4;color:#8f3013}.na{background:#edf0f3;color:#4c5c6b}.idx a span{padding-left:29px}.idx a{padding-block:10px}article h3{margin-top:12px}</style></head><body><nav><div><a href="#overview">Results</a><a href="#index">By show</a><a href="#haruhi">Haruhi</a><a href="#naruto">Naruto</a><a href="#traits">Traits</a><a href="#sensitivity">Sensitivity</a><a href="#rules">Settings</a><a href="#checklist">Checklist</a></div></nav><main>''']
for key,title,cat,items in pages:
 if key=='goalindex':continue
 if key=='group0':
  out.append('<header id="index"><h2>All 39 installments</h2><p>Choose a show to see your original comments next to the full trial result.</p><p class="muted">'+e(guide)+'</p><div class="idx">'+''.join(f'<a href="#s{i}">{chip(verdict(i))}<b>{e(short(i))}</b><span>{e(label(i,trial(i)))}</span></a>' for i in order)+'</div></header>')
 if key.startswith('group'):
  out.extend(article(i) for kind,i in items);continue
 out.append(f'<section id="{key}"><div class="eyebrow">{e(cat)}</div><h2>{e(title)}</h2>')
 if key=='overview':out.append('<div class="jump"><a href="#changes1">Gains and losses</a><a href="#option">Four narrower changes</a><a href="#lifts">Rises</a><a href="#abyss">Takt &amp; Naruto S3</a><a href="#sakamoto">Sakamoto &amp; Dandadan</a><a href="#peaks">Peak count</a><a href="#fallback">Fallbacks</a></div>')
 if key=='checklist':out.append('<p class="muted">Check items as you review them. Checkmarks are local to this page and may reset when you reopen it.</p>')
 for k,v in items:
  if k=='t':
   t=table(v[0],v[1])
   for i in order:t=t.replace('<td>'+e(short(i))+'</td>','<td><a href="#s'+str(i)+'">'+e(short(i))+'</a></td>')
   if v[0][-1]=='Goal?':
    for flag in ['Y','N','—']:t=t.replace('<td>'+flag+'</td>','<td>'+chip(flag)+'</td>')
   out.append(t)
  if k=='p':out.append(par(v))
  if k=='note':out.append('<p class="note">'+e(v)+'</p>')
  if k=='h':out.append('<h3>'+e(v)+'</h3>')
  if k=='small':out.append('<p class="muted">'+e(v)+'</p>')
  if k=='todo':out.append('<label><input type="checkbox"><span>'+e(v)+'</span></label>')
  if k=='g':out.append('<div class="scroll">'+chart(v)+'</div>')
 if key=='weights':out.append(f'<a href="{repo}Anime.txt">Anime.txt at the analyzed revision</a>')
 out.append('</section>')
out.append('</main></body></html>')
st=''.join(out);st=re.sub(r'<tr>(<td>[^<]+</td><td>(?:Yes|Title yes)</td>)',r'<tr class="yes">\1',st)
d=html.fromstring(st)
print(len(d.xpath("//article")),st.count("<article "),len(st))
assert len(d.xpath('//article'))==39
for a in d.xpath('//a[starts-with(@href,"#")]'):assert len(d.xpath('//*[@id="'+a.get('href')[1:]+'"]'))==1
print('boxes',len(d.xpath('//input')))
Path('Fingerprint-Review-2.html').write_text(st)
