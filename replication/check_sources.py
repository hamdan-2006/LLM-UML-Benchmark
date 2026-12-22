"""Check the structural fields and embedded PNG sources for this fixed PlantUML subset.
This checks text in the image metadata. It cannot assess rendering quality or the
semantic appropriateness of the creator's natural-language requirements.
"""
from pathlib import Path as P
import re,collections,json
from PIL import Image
I=P(__file__).resolve().parent/'inputs'
if not __debug__: raise RuntimeError("Enable assertions")
records=json.loads((I/'records.json').read_text(encoding='utf-8'))
extra=json.loads((I/'sequence_additions.json').read_text(encoding='utf-8'))
assert len(records)==90 and set(extra)=={f'SQ{x:03}' for x in range(11,21)}
assert set(records)=={x.parent.name for x in (I/'diagrams').glob('*/diagram.puml')}
G=collections.Counter(); errs=[]
for p in sorted((I/'diagrams').glob('*/diagram.puml')):
 d=p.parent.name;lines=[s.strip() for s in p.read_text(encoding='utf-8').splitlines() if s.strip()];g=records[d]['key']
 with Image.open(p.with_suffix('.png')) as im:
  embedded=im.info['plantuml'].split('@enduml')[0].splitlines()
  assert [x.strip() for x in embedded if x.strip()]==lines[:lines.index('@enduml')],d
 if d in extra:g={**g,'messages':g['messages']+[extra[d]]}
 alias={}
 def check(k,a,ordered=False):
  b=g[k]
  normal=lambda s:json.dumps(s,sort_keys=True)
  diff=(lambda x:x) if ordered else lambda x:sorted(map(normal,x))
  if diff(b)!=diff(a):
   errs.append((d,k))
   if len(errs)<12:print(d,k,'only src',str([i for i in a if i not in b])[:180],'only key',str([i for i in b if i not in a])[:180])
  G[k]+=len(b)
 def names(kind):
  ar=[]
  for s in lines:
   if not s.startswith(kind+' '):continue
   val,sp,key=s[len(kind)+1:].partition(' as ')
   val=val.strip('"');alias[key or val]=val;ar.append(val)
  return ar
 if d.startswith('UC'):
  check('actors',names('actor'));check('use_cases',names('usecase'))
  links=collections.defaultdict(list)
  for s in lines:
   if not any(k in s for k in (' --> ',' --|> ',' .> ')):continue
   a,t,b=s.split()[:3]
   a,b=alias[a],alias[b]
   if t=='-->':links['associations'].append(dict(actor=a,use_case=b))
   elif t=='--|>':links['generalizations'].append(dict(specialized=a,general=b))
   elif '<<include>>' in s:links['include_relationships'].append(dict(base=a,included=b))
   elif '<<extend>>' in s:links['extend_relationships'].append(dict(extension=a,base=b))
   else:raise ValueError(s)
  for k in ['associations','generalizations','include_relationships','extend_relationships']:check(k,links[k])
 elif d.startswith('CL'):
  cs=[];rel=[]
  for s in lines:
   if s.startswith('class '):cs.append(dict(name=s.split()[1],attributes=[],operations=[]))
   elif s.startswith(('-','+')):cs[-1]['operations' if '(' in s else 'attributes'].append(s)
   elif s.startswith(('@','title','skinparam','}')):continue
   else:
    z=re.fullmatch(r'(\w+)(?: "([^"]+)")? (\S+) (?:"([^"]+)" )?(\w+)(?: : (.+))?',s);assert z,(s,d)
    a,am,t,bm,b,l=z.groups('')
    tp={'--':'association','*--':'composition','o--':'aggregation','..>':'dependency','--|>':'inheritance'}[t]
    rel.append(dict(source=a,target=b,type=tp,label=l,source_multiplicity=am,target_multiplicity=bm))
  check('classes',cs);check('relationships',rel)
  assert set(x['name'] for x in cs).issuperset({z[k] for z in rel for k in ('source','target')})
 else:
  check('participants',names('actor')+names('participant'),True)
  msgs=[];frags=[]
  for s in lines:
   if re.match(r'^\w+ -+>+ ',s):
    a,t,b,l=re.fullmatch(r'(\w+) (-+>+) (\w+): (.*)',s).groups()
    mtype={'->':'synchronous','-->':'return','->>':'asynchronous'}[t]
    if a==b and t=='->':mtype='self'
    msgs.append(dict(sequence=len(msgs)+1,sender=alias[a],receiver=alias[b],message=l,type=mtype))
   elif s.startswith('alt '):frags.append(dict(type='alt',condition=s[4:],else_condition='')); G['framed']+=1
   elif s.startswith('else '):frags[-1]['else_condition']=s[5:]
   elif re.match(r'^(alt|opt|par|loop|break|ref|critical): ',s):
    t,z=s.split(': ',1);c,_,e=z.partition(' / else ');frags.append(dict(type=t,condition=c,else_condition=e));G['note']+=1
   elif not s.startswith(('@','title ','autonumber','actor ','participant ','end','note ','Combined fragments')):raise ValueError(s)
  check('messages',msgs,True);check('combined_fragments',frags)
 G['fr']+=len(g['functional_requirements'])
print(G,'differences',len(errs),errs[:33])

assert not errs and G['messages']==290 and G['fr']==433 and G['framed']==10 and G['note']==39
print("All 90 structural references agree with the source after the ten additions.")
