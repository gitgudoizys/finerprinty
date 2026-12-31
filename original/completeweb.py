import re
from secondary import *
from lxml import html
def table(headers,lines,cl=''):
 return '<div class="scroll"><table class="'+cl+'"><thead><tr>'+''.join('<th>'+escape(z)+'</th>' for z in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(z)+'</td>' for z in row)+'</tr>' for row in lines)+'</tbody></table></div>'
def chart(i):
 s=data[i];x=s['scores'];n=len(x);k=s['k'];h=161;X=lambda j:37+816*j/(n-1);Y=lambda v:134-v*12
 v='<svg viewBox="0 0 875 161" role="img" aria-label="Episode scores in order for '+escape(short(i))+'">'
 for a in [2,4,6,8,10]:
  v+=f'<path d="M30 {Y(a)} H865" stroke="#d4e0df"/><text x="18" y="{Y(a)+4}">{a}</text>'
 for l,r in [(0,k),(k,n-k),(n-k,n)]:
  m=mean(x[l:r]);v+=f'<path d="M{X(l)-5} {Y(m)} H{X(r-1)+5}" stroke="#bd572e" stroke-width="2.5" stroke-dasharray="6 3"/>'
 v+='<polyline points="'+' '.join(f'{X(j)},{Y(z)}' for j,z in enumerate(x))+'" stroke="#08766c" stroke-width="2.8" fill="none"/>'
 for j,z in enumerate(x):
  v+=f'<circle cx="{X(j)}" cy="{Y(z)}" r="4" fill="#0b4651"><title>{ep(j+1)} · {fmt(z)}</title></circle>'
  if n<=26 or (j%3==0 and j<n-2) or j==n-1:v+=f'<text x="{X(j)}" y="149">{j+1}</text>'
 return v+'</svg>'
def links(ids):return ''.join(f'<a href="#s{i}">{escape(short(i))}</a>' for i in ids)
def block(id1,title,items):
 return '<section id="'+id1+'"><div class="eyebrow">Review notes</div><h2>'+title+'</h2>'+''.join(f'<h3>{escape(t)}</h3><p>{escape(b)}</p>' for t,b in items)+'</section>'
def make():
 parts=['''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Episode fingerprints by show</title><style>
:root{--teal:#07645f;--navy:#142f42;--weak:#4a6272;--line:#d4e0df;--fog:#eff5f4}*{box-sizing:border-box}body{margin:0;background:#edf2f1;color:var(--navy);font:16px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main,nav div{max-width:1020px;margin:auto}nav{background:#142f42;color:white;position:sticky;top:0;z-index:2}nav div{display:flex;gap:20px;padding:13px 20px;align-items:center;overflow:auto;font-size:14px}nav a{color:#f8fffe;white-space:nowrap;text-decoration:none}nav a:first-child{font-weight:bold;margin-right:auto}
section,article,header{background:white;margin:16px auto;padding:30px 42px;border-radius:8px;scroll-margin-top:70px}
h1,h2,h3,p{margin:0 0 10px}h1{font-size:clamp(30px,5vw,44px);line-height:1.12;letter-spacing:-1px}h2{font-size:26px;line-height:1.25}h3{font-size:18px;color:var(--teal);margin-top:20px}
.eyebrow{letter-spacing:1.7px;text-transform:uppercase;font-size:12px;color:var(--teal);font-weight:bold;margin-bottom:12px}.muted,small{color:var(--weak);font-size:14px}a{color:var(--teal);text-underline-offset:3px}a:hover{color:#bb5e35}a:focus-visible,summary:focus-visible{outline:3px solid #dc8b60;outline-offset:3px}
.jump{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.jump a{padding:5px 9px;border:1px solid #b7d6cf;border-radius:5px;text-decoration:none;font-size:14px}.jump a:hover{background:#e6f4ef}
.idx{display:grid;grid-template-columns:repeat(3,1fr);gap:0 18px}.idx a{padding:7px 0;border-bottom:1px solid var(--line);font-size:14px;text-decoration:none}.idx span{display:block;color:#536879;font-size:13px}
.note{border-left:4px solid #c76632;padding:11px 14px;background:#fbf4eb;margin:15px 0}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:8px;border-bottom:1px solid #dce6e4;vertical-align:top}th{background:#173e50;color:white;font-size:13px}td:first-child{font-weight:600}tr:nth-child(even){background:#f3f7f7}.rank tr:first-child td{background:#dff2ed;color:#035950;font-weight:700}.scroll{overflow:auto;margin:10px 0}.math{min-width:690px}.math td:nth-child(2){width:38%}.math td:nth-child(4),.rank td:nth-child(2){white-space:nowrap}.math td:last-child{font-weight:bold;color:var(--teal)}
table.traits tr.yes td{background:#d8f2e9;color:#05594f}.traits td:first-child{width:23%}.traits td:nth-child(2){font-weight:bold}.traits{min-width:530px}details{margin:10px 0;background:#f6f9f9;border:1px solid var(--line);padding:12px 16px;border-radius:6px}details details{background:white}summary{cursor:pointer;color:var(--teal);font-weight:650}summary:hover{text-decoration:underline}details[open]>summary{margin-bottom:12px}svg{display:block;width:100%;min-width:500px}svg text{font:12px system-ui;text-anchor:middle;fill:#4d6474}article:target,section:target{box-shadow:0 0 0 2px var(--teal)}.end{display:flex;justify-content:space-between;margin-top:16px;font-size:14px}p:last-child{margin-bottom:0}
@media(max-width:760px){article,header,section{padding:18px 14px;border-radius:0}nav div{padding:12px;gap:14px}.idx{grid-template-columns:repeat(2,1fr)}.rank{min-width:480px}body{font-size:15px}h2{font-size:22px}details{padding:10px}.scroll{font-size:12px}}@media print{nav,.end{display:none}section,article{break-before:page}header,article,section{margin:0;padding:10px}body{background:white}details{break-inside:avoid}}
</style></head><body><nav><div><a href="#index">Show index</a><a href="#traits">Traits</a><a href="#fallback">Fallbacks</a><a href="#lifts">Late Bloomer &amp; Clutch</a><a href="#method">Method</a><a href="#issues">Complaint list</a></div></nav><main><header id="index"><div class="eyebrow">Episode fingerprints &nbsp; / &nbsp; Draft 1 &nbsp; / &nbsp; 29 December 2026</div><h1>Fingerprint review by show</h1><p>39 eligible installments · 81 primary matches · 55 secondary traits · 1 combined title trait. Choose a show to see T01–T17, F01–F04 and the original primary calculations.</p><h3>Cases you flagged</h3><div class="jump">'''+links(keyids)+'''</div><p class="note"><strong>New fallback rules.</strong> A mean of 8 is enough for Simply good when there is no primary winner. <a href="#fallback">See all 19 fallback assignments, including 11 short runs.</a></p><h3>Eligible installments and their draft winners</h3><div class="idx">''']
 for i in order:
  s=data[i];q=s['new'][0];parts.append(f'<a href="#s{i}"><b>{escape(short(i))}</b><span>{q["name"]} &nbsp; {grade(q)} · {len(passed(i))} traits</span></a>')
 parts.append('</div></header>')
 parts.append('<section id="traits"><h2>Secondary traits across shows</h2><p>'+traitcount+'</p><p>'+traitintro+'</p>'+table(tc,tallies(),'traits')+'<p class="muted">A dash marks a new secondary trait. Anthology was previously a primary pattern.</p><a href="#traitrules">How the tests work</a></section>')
 parts.append('<section id="fallback"><h2>Fallbacks across all 50 installments</h2><p>'+fintro+'</p>'+table(fh,frlist(),'fbs')+'<h3>Eligible installments without a primary match</h3>'+table(fcols,flist(),'fbs')+'<h3>Short installments</h3><p>F01 applies before mean-based rules. Individual traits and primary patterns need at least six scores. No selection is empty.</p>'+table(shcols,shorttable(),'traits')+'</section>')
 for j,i in enumerate(order):
  s=data[i];t,headline=info(i);q=s['new'][0];p=f'<article id="s{i}"><div class="eyebrow">Show review &nbsp; {j+1:02d} / 39 &nbsp; · &nbsp; {s["old"]} → {q["name"]}</div><h2>{escape(name(i))}</h2><p class="note">{escape(notes[i])}</p>'
  if s['all']:p+=table(rcols,rankings(i),'rank')
  else:p+='<p>'+fall(s)+'</p>'
  p+=f'<h3>{escape(marks(i))}</h3><p>{escape(tchanges(i))}</p><details><summary>All 17 trait checks and 4 fallback rules</summary><p>{traitintro}</p>'+table(tcols,trows(i),'traits')+f'<p>{arcinfo(i)}</p><p>{titlecase(i)}</p><h3>{ftext(s)}</h3>'+table(['Fallback','Result','Reason'],frows(i),'traits')+'<p><a href="#traitrules">Trait definitions and assumptions</a></p></details>'
  p+=f'<p class="muted"><b>{headline}</b> {testexplain}</p><p><strong>Repository strengths</strong> &nbsp; {old(s)}</p><p class="muted">The old 0.55 admission scale and draft point ranges are separate. Points rank eligible patterns. They are not probabilities.</p><div class="scroll">{chart(i)}</div><p class="muted">Episode number along the bottom. Dashed lines mark the three window averages.</p><p>{t}</p><details><summary>Exact scores in viewing order</summary>{plotdesc(s)}</details>'
  if s['all']:
   p+='<h3>How each match earned its points</h3>'
   for m in s['new']:
    lead,lines=proof(s,m)
    p+=f'<details><summary>{caption(m)} &nbsp; / &nbsp; {span(m)}</summary><p>{escape(lead)}</p><p><b>{formula(m)}</b></p><p class="muted">{how}</p>'+table(cols,lines,'math')+'</details>'
  failed=misses(i);p+=f'<details {"open" if not s["all"] else ""}><summary>Why the other {len(failed)} patterns miss</summary><p>{floorline(s)}</p>'+table(['Pattern','Decisive requirement or priority rule'],failed)+'</details>'
  p+='<div class="end"><a href="#index">↑ All shows</a>'+ (f'<a href="#s{order[j+1]}">Next · {escape(short(order[j+1]))} →</a>' if j+1<len(order) else '<a href="#lifts">Compare finishes →</a>')+'</div></article>';parts.append(p)
 parts.append(block('traitrules','How the trait checks work',tguide+[('Reversals','Keep changes of at least 0.75. Count direction changes between retained moves and divide by the number of transitions. With fewer than two retained moves the rate is zero.')]))
 parts.append(block('lifts','How the different lifts and finishes work',faq))
 refs=' · '.join(f'<a href="{repo+path}">{path.split("/")[-1]}</a>' for path in ['Anime.txt','review_helper/database.py','review_helper/analysis.py','web/js/epgraphs/archetypes.js','web/js/epgraphs/episode-signature.js','web/js/views/show.js'])
 parts.append(block('method','Reading the results',method)[:-10]+f'<h3>Sources</h3><p>Fingerprint-Formula-Review(1).txt, Draft 1 and GitHub revision ef13484.</p>{refs}</section>')
 parts.append(block('issues','Your eight complaints before any changes',[(f'{j+1}. {a}',b) for j,(a,b) in enumerate(issues)])+'</main></body></html>')
 st=''.join(parts);st=re.sub(r'<tr>(<td>[^<]+</td><td>(?:Yes|Title yes)</td>)',r'<tr class="yes">\1',st);d=html.fromstring(st)
 assert len(d.xpath('//article'))==39
 for a in d.xpath('//a[starts-with(@href,"#")]'):assert len(d.xpath('//*[@id="'+a.get('href')[1:]+'"]'))==1
 assert len(d.xpath('//table[@class="math"]'))==81
 for article in d.xpath('//article'):
  assert len(article.xpath('.//table[@class="math"]'))+len(article.xpath('.//table[@class=""]/tbody/tr'))==21
 open('Fingerprint-by-Show-Complete.html','w').write(st)
if __name__=='__main__':make()
