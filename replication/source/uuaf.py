from __future__ import annotations
import argparse,csv,json,sys
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from source.metrics import evaluate_class,evaluate_sequence,evaluate_usecase
from source.normalize import normalize_class,normalize_sequence,normalize_usecase

def load(p): return json.loads(p.read_text(encoding='utf-8'))
def save(p,d): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
def write_csv(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    if not rows: p.write_text('',encoding='utf-8'); return
    fields=[]
    for r in rows:
        for k in r:
            if k not in fields: fields.append(k)
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def mean(v): return sum(v)/len(v) if v else 0.0
def completeness(parsed,schema):
    req=schema.get('required',[]); return sum(k in parsed for k in req)/len(req) if req else 1.0
def dims_uc(m):
    d=m['dimensions']; return {'structural_understanding':mean([d['actors']['f1'],d['use_cases']['f1']]),'relationship_understanding':mean([d['associations']['f1'],d['include_relationships']['f1'],d['extend_relationships']['f1'],d['generalizations']['f1']]),'behavioral_understanding':None,'functional_understanding':m['requirements']['f1']}
def dims_cl(m):
    d=m['dimensions']; return {'structural_understanding':mean([d['classes']['f1'],d['attributes']['f1'],d['operations']['f1']]),'relationship_understanding':mean([d['relationships_exact']['f1'],d['relationship_type']['f1'],d['multiplicity']['f1']]),'behavioral_understanding':None,'functional_understanding':m['requirements']['f1']}
def dims_sq(m):
    d=m['dimensions']; return {'structural_understanding':mean([d['participants']['f1'],d['messages']['f1']]),'relationship_understanding':mean([d['messages']['f1'],d['message_type']['f1']]),'behavioral_understanding':mean([d['message_order']['f1'],d['combined_fragments']['f1']]),'functional_understanding':m['requirements']['f1']}
def composite(d): return mean([x for x in d.values() if isinstance(x,(int,float))])
def details(m):
    r={}
    for n,v in m.get('dimensions',{}).items():
        for k in ('precision','recall','f1','tp','fp','fn'): r[f'{n}_{k}']=v.get(k)
    q=m.get('requirements',{}); r.update({'requirement_coverage':q.get('coverage'),'requirement_supported_precision':q.get('supported_precision'),'requirement_f1':q.get('f1'),'unsupported_requirement_rate':q.get('unsupported_rate')}); return r
