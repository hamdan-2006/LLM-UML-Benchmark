from __future__ import annotations
import argparse,csv,json,sys
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from evaluation.task1.metrics import evaluate_class,evaluate_sequence,evaluate_usecase
from evaluation.task1.normalize import normalize_class,normalize_sequence,normalize_usecase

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

def main():
    p=argparse.ArgumentParser(); p.add_argument('run_folder'); a=p.parse_args(); rr=Path(a.run_folder).resolve(); mf=load(rr/'run_manifest.json')
    cases=[]; bytype=defaultdict(list); det=defaultdict(list)
    for item in mf['cases']:
        did,dtype=item['diagram_id'],item['diagram_type']; out=rr/item['relative_path']; ex=load(out/'execution.json'); n=int(did[-3:]); case=ROOT/'benchmark'/'cases'/f'CASE{n:03d}'/did; md=load(case/'metadata.json')
        row={'diagram_id':did,'diagram_type':dtype,'domain':md.get('domain',''),'complexity':md.get('complexity',''),'status':item['status'],'json_valid':False,'schema_valid':bool(ex.get('schema_valid',False)),'required_field_completeness':0.0,'structural_understanding':0.0,'relationship_understanding':0.0,'behavioral_understanding':None,'functional_understanding':0.0,'representation_quality':0.0,'uml_understanding_score':0.0,'elapsed_seconds':ex.get('elapsed_seconds'),'input_tokens':ex.get('input_tokens'),'output_tokens':ex.get('output_tokens')}
        if item['status'] in {'success','schema_error'}:
            pred,gold,schema=load(out/'parsed.json'),load(case/'task1_gold.json'),load(out/'schema_snapshot.json'); row['json_valid']=True; row['required_field_completeness']=completeness(pred,schema); row['representation_quality']=mean([1.0,1.0 if row['schema_valid'] else 0.0,row['required_field_completeness']])
            if dtype=='UseCase': m=evaluate_usecase(normalize_usecase(pred),normalize_usecase(gold)); d=dims_uc(m)
            elif dtype=='Class': m=evaluate_class(normalize_class(pred),normalize_class(gold)); d=dims_cl(m)
            else: m=evaluate_sequence(normalize_sequence(pred),normalize_sequence(gold)); d=dims_sq(m)
            d['representation_quality']=row['representation_quality']; row.update(d); row['uml_understanding_score']=composite(d); det[dtype].append({'diagram_id':did,**details(m)}); save(out/'uuaf_assessment.json',{'diagram_id':did,'diagram_type':dtype,'dimensions':d,'uml_understanding_score':row['uml_understanding_score'],'operational_metrics':m})
        cases.append(row); bytype[dtype].append(row.copy())
    ad=rr/'assessment'; dd=rr/'details'; write_csv(ad/'case_assessment.csv',cases); write_csv(ad/'usecase_assessment.csv',bytype['UseCase']); write_csv(ad/'class_assessment.csv',bytype['Class']); write_csv(ad/'sequence_assessment.csv',bytype['Sequence']); write_csv(dd/'usecase_detailed_metrics.csv',det['UseCase']); write_csv(dd/'class_detailed_metrics.csv',det['Class']); write_csv(dd/'sequence_detailed_metrics.csv',det['Sequence'])
    names=['structural_understanding','relationship_understanding','behavioral_understanding','functional_understanding','representation_quality','uml_understanding_score']; summary={'run_id':mf['run_id'],'provider':mf['provider'],'model_id':mf['model_id'],'evaluated_cases':len(cases),'dimensions':{},'by_diagram_type':{}}
    for name in names: summary['dimensions'][name]=mean([r[name] for r in cases if isinstance(r.get(name),(int,float))])
    for dtype,rows in bytype.items(): summary['by_diagram_type'][dtype]={name:(mean([r[name] for r in rows if isinstance(r.get(name),(int,float))]) if any(isinstance(r.get(name),(int,float)) for r in rows) else None) for name in names}
    save(ad/'model_assessment.json',summary); print(json.dumps(summary,indent=2)); print(f'\nUUAF assessment saved in: {ad}')
if __name__=='__main__': main()
