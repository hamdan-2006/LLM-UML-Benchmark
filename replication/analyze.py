"""Offline replay of Task 1 and the additional analyses. No services or keys needed."""
from pathlib import Path
from itertools import combinations
import hashlib, json, os, re
import numpy as np
import pandas as pd
from jsonschema import Draft202012Validator
from scipy.stats import friedmanchisquare
from model_stats import signed_rank
import review_stats
from source.uuaf import (evaluate_class,evaluate_sequence,evaluate_usecase,normalize_class,
    normalize_usecase,normalize_sequence,completeness,composite,dims_cl,dims_sq,dims_uc)
from source.json_response import parse_json_response
from source.metrics import req_score,SequenceMatcher
os.chdir(Path(__file__).resolve().parent)
if not __debug__:
    raise RuntimeError("Run without -O so the verification assertions remain active.")
I=Path('inputs')
O=Path('results')
O.mkdir(exist_ok=True)
def read(file):
    return json.loads((I/file).read_text(encoding='utf-8'))
def emit(d,name):
    d.to_csv(O/(name+'.csv'),index=False,float_format='%.12g')
def ignore_visibility(model):
    for cls in model['classes'].values():
        for slot in ['attributes','operations']:
            cls[slot]=sorted(set(re.sub(r'^[+#~-]\s*','',s) for s in cls[slot]))
    return model
def holm(p):
    p=np.asarray(p)
    order=np.argsort(p)
    adjusted=np.maximum.accumulate(p[order]*np.arange(len(p),0,-1))
    return adjusted[np.argsort(order)].clip(max=1)
methods={'UseCase':(normalize_usecase,evaluate_usecase,dims_uc),
         'Class':(normalize_class,evaluate_class,dims_cl),
         'Sequence':(normalize_sequence,evaluate_sequence,dims_sq)}
records=read('records.json')
additions=read('sequence_additions.json')
assert set(additions)=={f'SQ{i:03d}' for i in range(11,21)}
original_rows=[]
for did,change in additions.items():
    key=records[did]['key']
    source=(I/'diagrams'/did/'diagram.puml').read_text(encoding='utf-8')
    mapping={alias:name for name,alias in re.findall(r'^(?:actor|participant) "([^"]+)" as (\w+)',source,re.M)}
    arrow=re.findall(r'^\s*(\w+) --> (\w+): displayFailure\(reason\)',source,re.M)
    assert len(arrow)==1
    a,b=arrow[0]
    order=len(re.findall(r'^\s*\w+ -+>+ \w+: ',source,re.M))
    assert change==dict(sequence=order,sender=mapping[a],receiver=mapping[b],message='displayFailure(reason)',type='return')
    assert order==len(key['messages'])+1
    records[did]['key']={**key,'messages':key['messages']+[change]}
    Draft202012Validator(read('Sequence_schema_snapshot.json')).validate(records[did]['key'])

reported=pd.read_csv(I/'reported.csv',float_precision='round_trip').set_index(['provider','diagram_id'])
assert len(records)==90 and len(reported)==270 and reported.index.is_unique
rows=[]
examples=[]
for did,record in records.items():
    key=record['key']
    view=key['diagram_type']
    norm,score,aggregate=methods[view]
    schema=read(view+'_schema_snapshot.json')
    for provider,run in record['responses'].items():
        log=run['log']
        orig=reported.loc[(provider,did)]
        assert orig.json_valid and orig.status==("success" if orig.schema_valid else "schema_error")
        assert orig.input_tokens==log["input_tokens"] and orig.output_tokens==log["output_tokens"]
        assert abs(orig.elapsed_seconds-log["elapsed_seconds"])<1e-10
        assert orig.model_id==log['model_id'] and orig.domain==record['metadata']['domain']
        assert orig.complexity==record['metadata']['complexity'] and orig.diagram_type==view
        assert log['image_sha256']==hashlib.sha256((I/'diagrams'/did/'diagram.png').read_bytes()).hexdigest()
        for artifact, suffix in [('prompt','_prompt_snapshot.md'), ('schema','_schema_snapshot.json')]:
            assert log[artifact+'_sha256']==hashlib.sha256((I/(view+suffix)).read_bytes()).hexdigest(),(did,artifact)
        assert log['diagram_id']==did and log['provider']==provider
        cfg=read(provider+'.json')
        assert cfg['run_id']==orig.run_id and cfg['model_id']==log['model_id']
        assert all(log[x]==cfg[x] for x in ('temperature','top_p','max_output_tokens'))
        recovered=parse_json_response(run['raw'])
        assert recovered.data==run['parsed'] and recovered.recovery_method==log['json_recovery_method']
        assert recovered.direct_json_valid==log['direct_json_valid']
        issues=list(Draft202012Validator(schema).iter_errors(recovered.data))
        schema_ok=not issues
        assert schema_ok==log['schema_valid']==orig.schema_valid
        c=completeness(recovered.data,schema)
        assert c==orig.required_field_completeness
        pred,gold=norm(recovered.data),norm(key)
        details=score(pred,gold)
        dims=aggregate(details)
        dims['representation_quality']=(1+int(schema_ok)+c)/3
        composite_score=composite(dims)
        old_dims=dims.copy()
        if did in additions:
            old_key={**key,'messages':key['messages'][:-1]}
            old_dims=aggregate(score(pred,norm(old_key)))
            old_dims['representation_quality']=dims['representation_quality']
        orig_score=composite(old_dims)
        for name,value in dict(**old_dims,uml_understanding_score=orig_score).items():
            assert (value is None and pd.isna(orig[name])) or abs(value-orig[name])<1e-12,(did,name,value,orig[name])
        original_rows.append(dict(model=provider,id=did,scenario=record['metadata']['common_case_id'],
           original=orig_score,corrected=composite_score,delta=composite_score-orig_score,
           **{'original_'+x:y for x,y in old_dims.items()},**{'corrected_'+x:y for x,y in dims.items()}))
        row=dict(model=provider,id=did,scenario=record['metadata']['common_case_id'],view=view,
                 complexity=orig.complexity,domain=orig.domain,parse=recovered.recovery_method,
                 direct=recovered.direct_json_valid,schema=schema_ok,complete=c,
                 violations=' | '.join(sorted(set(str(e.path[0]) if e.path else e.validator for e in issues))),
                 seconds=log['elapsed_seconds'],input=log['input_tokens'],output=log['output_tokens'],
                 **{k.split('_')[0]:v for k,v in dims.items()},composite=composite_score)
        for slot,value in details['dimensions'].items():
            row['f1_'+slot]=value['f1']
        p,g=pred['functional_requirements'],gold['functional_requirements']
        row['predicted_n'],row['reference_n']=len(p),len(g)
        for cutoff in [.60,.70,.80,.90,1.0]:
            val=req_score(p,g,cutoff)['f1']
            row['threshold_'+str(round(cutoff*100))]=val
            row['score_'+str(round(cutoff*100))]=composite_score+(val-row['functional'])/len([v for v in dims.values() if v is not None])
        if view=='Class':
            relaxed=score(ignore_visibility(norm(recovered.data)),ignore_visibility(norm(key)))
            row['without_visibility']=aggregate(relaxed)['structural_understanding']
        if did in ('UC001','SQ001','CL001'):
            for a in p:
                for b in g:
                    examples.append(dict(id=did,model=provider,output=a,reference=b,ratio=SequenceMatcher(None,a,b).ratio()))
        rows.append(row)
df=pd.DataFrame(rows)
assert len(df)==270 and df.groupby(['model','scenario']).size().eq(3).all()
df['perfect_structure']=df.structural.eq(1)
df['no_match']=df.functional.eq(0)
df['joint']=df.perfect_structure & df.no_match
df['direct_and_schema']=df.direct & df.schema
assert len(df.scenario.unique())==30 and df.groupby(['scenario','model']).view.nunique().eq(3).all()
assert df.groupby('scenario').complexity.nunique().eq(1).all()
assert df.groupby(['domain','complexity']).scenario.nunique().eq(1).all()
assert df.groupby(['domain','complexity']).ngroups==30
assert np.allclose(df['threshold_70'],df['functional'],rtol=0,atol=1e-12)
df['empty_joint']=df.joint & df.predicted_n.eq(0)
df['nonempty_joint']=df.joint & df.predicted_n.gt(0)
emit(df,'cases')
comparison=pd.DataFrame(original_rows)
assert comparison.loc[comparison.delta.abs()>1e-12,'id'].value_counts().to_dict()==dict.fromkeys(additions,3)
comparison.to_csv(O/'key_comparison.csv',index=False,float_format='%.17g')
emit(pd.DataFrame(examples),'example_pairs')
print('Verified all 270 original scores, image hashes, parsing and schema outcomes. Corrected 10 keys and recalculated 30 scores.')
for name,groups in [('means',['model']),('by_view',['model','view']),('by_level',['model','complexity']),
                    ('by_view_level',['model','view','complexity']),('scenarios',['model','scenario'])]:
    agg=df.groupby(groups).mean(numeric_only=True).reset_index()
    emit(agg,name)
    if name=='scenarios': sc=agg
for group in [['model'],['model','view']]:
    counts=df.groupby(group)[['perfect_structure','no_match','joint','empty_joint','nonempty_joint','direct','schema','direct_and_schema']].sum()
    print(counts.to_string())
    emit(counts.reset_index(),'counts_'+group[-1])
print(df.loc[~df.schema,['id','parse','violations']])
print(df.groupby('model')[['threshold_60','threshold_70','threshold_80','threshold_90','threshold_100','score_60','score_80','score_100','without_visibility']].mean().to_string())
print('Class structural change counts',df[df.without_visibility.sub(df.structural)>1e-10].groupby('model').size())
print('Empty predictions',df.predicted_n.eq(0).groupby(df.model).sum())
print('Total perfect, no match, both',df[['perfect_structure','no_match','joint']].sum())
tests=[]
pairs=[]
for label,frame,key,metric in [
    *[('Scenario',sc,'scenario',m) for m in ('composite','structural','relationship','functional')],
    *[(v,df[df.view==v],'id','composite') for v in methods],
    ('Sequence',df[df.view=='Sequence'],'id','behavioral'),
    *[('Level '+v,df[df.complexity==v],'id','composite') for v in ['Low','Medium','High']],
    *[('Pooled',df,'id',m) for m in ('composite','structural','relationship','functional')]]:
    z=frame.pivot(index=key,columns='model',values=metric)
    # Collapse floating-point noise before ranking. No rounding of scores in summaries.
    z=z.round(12)
    x,p=friedmanchisquare(*z.to_numpy().T)
    tests.append(dict(analysis=label,outcome=metric,n=len(z),chi2=x,p=p,W=x/(2*len(z))))
    group=[]
    for a,b in combinations(z.columns,2):
        diff=(z[a]-z[b]).round(12)
        w,raw,count,test_method=signed_rank(diff)
        group.append(dict(analysis=label,outcome=metric,a=a,b=b,delta=diff.mean(),W=w,p=raw,nonzero=count,method=test_method))
    for r,adj in zip(group,holm([x['p'] for x in group])):
        r['adjusted']=adj
        pairs.append(r)
tests=pd.DataFrame(tests)
tests['p_across_views']=np.nan
mask=tests.analysis.isin(methods)&tests.outcome.eq('composite')
tests.loc[mask,'p_across_views']=holm(tests.loc[mask,'p'])
print(tests.to_string(index=False))
emit(tests,'friedman')
pairs=pd.DataFrame(pairs)
emit(pairs,'paired')
# Isolate the scoring correction and preserve both sets of tests.
changes=[]
for version in ('original','corrected'):
    for block in ('id','scenario'):
        z=comparison.groupby([block,'model'])[version].mean().unstack().round(12)
        chi,p0=friedmanchisquare(*z.to_numpy().T)
        group=[]
        for a,b in combinations(z.columns,2):
            diff=(z[a]-z[b]).round(12)
            w,pw,count,test_method=signed_rank(diff)
            group.append(dict(version=version,block=block,n=len(z),chi2=chi,p_omnibus=p0,a=a,b=b,
                              delta=diff.mean(),W=w,p=pw,nonzero=count,method=test_method))
        for item,adj in zip(group,holm([r['p'] for r in group])):
            changes.append(dict(**item,adjusted=adj))
emit(pd.DataFrame(changes),'test_comparison')
# Only four diagrams distinguish model formats, each in a different scenario.
# Enumerate the provider with the unique low score under conditional exchangeability.
from itertools import product
rmat=df.pivot(index='id',columns='model',values='representation')
informative=rmat[rmat.nunique(axis=1)>1]
assert len(informative)==4 and (informative.idxmin(axis=1)=='gemini').all()
assert (informative.eq(informative.max(axis=1),axis=0).sum(axis=1)==2).all()
x,p=friedmanchisquare(*rmat.to_numpy().T)
allocations=list(product(range(3),repeat=len(informative)))
extreme=sum(len(set(assign))==1 for assign in allocations)
emit(pd.DataFrame([dict(n=len(rmat),informative=len(informative),chi2=x,asymptotic_p=p,
    assignments=len(allocations),extreme=extreme,conditional_p=extreme/len(allocations))]),'representation_check')
print(pairs.iloc[:24].to_string(index=False))
z=df.pivot(index='id',columns='model',values='composite').round(12)
tops=z.eq(z.max(axis=1),axis=0)
wins=pd.DataFrame({'sole':tops[tops.sum(axis=1)==1].sum(),'shared':tops[tops.sum(axis=1)>1].sum()})
print(wins)
emit(wins.rename_axis('model').reset_index(),'highest')
# Preserve the worksheet keys, verify the documented mapping, and keep scores independent of domain labels.
rev=pd.read_csv(I/'reviews.csv')
crit=['c'+str(i) for i in range(1,13)]
assert len(rev)==180 and rev[crit].isin(range(1,6)).all().all()
rev['mean']=rev[crit].mean(axis=1)
left,right=[rev[rev.reviewer.eq(k)].set_index('id').sort_index() for k in [1,2]]
assert left.index.equals(right.index) and left.index.is_unique
assert left.assigned.equals(right.assigned) and left.perceived.equals(right.perceived)
links=pd.read_csv(I/'review_map.csv',dtype=str).set_index('worksheet_id').sort_index()
assert len(links)==90 and links.index.is_unique and links.index.equals(left.index)
assert set(links.diagram_id)==set(records) and links.diagram_id.is_unique
assert all(links.view==left['view']) and all(links.assigned==left.assigned)
assert all(links.r2_original_domain==links.benchmark_domain)
assert links.groupby('scenario_id').size().eq(3).all() and links.scenario_id.nunique()==30
assert links.groupby('scenario_id')['view'].nunique().eq(3).all()
for wid,row in links.iterrows():
    kind,level,k=re.fullmatch(r'(UC|CL|SQ)-([LMH])(\d{2})',wid).groups()
    assert 1<=int(k)<=10
    num={'L':0,'M':10,'H':20}[level]+int(k)
    assert row.diagram_id==kind+str(num).zfill(3) and row.scenario_id=='CASE'+str(num).zfill(3)
    md=records[row.diagram_id]['metadata']
    assert (row.benchmark_domain,row.assigned,row['view'].replace(' ',''),row.scenario_id)==(md['domain'],md['complexity'],md['diagram_type'],md['common_case_id'])
    source=(I/'diagrams'/row.diagram_id/'diagram.puml').read_text(encoding='utf-8')
    assert 'title '+row.diagram_id+' - '+row.system in source.splitlines()
assert left['view'].equals(right['view'])
print('Verified 90 worksheet IDs and domains, with three views per scenario.')
summary=pd.DataFrame({'criterion':crit,'r1':left[crit].mean(),'r2':right[crit].mean(),'pooled':rev[crit].mean(),
    'exact':left[crit].eq(right[crit]).mean(),'within_one':(left[crit]-right[crit]).abs().le(1).mean()})
emit(summary,'review_criteria')
print(summary)
quality=rev.groupby(['assigned','reviewer'])['mean'].agg(['mean','std']).reset_index()
print(quality)
emit(quality,'review_quality')
acts=pd.crosstab(left.action,right.action)
print(acts, left[left.perceived!=left.assigned].index)
print(rev.groupby(['reviewer','assigned','action']).size())
acts.to_csv(O/'actions.csv')
q=np.column_stack([left['mean'],right['mean']])
n,k=q.shape
grand=q.mean()
subjects=k*q.mean(axis=1).var(ddof=1)
raters=n*q.mean(axis=0).var(ddof=1)
residual=((q-q.mean(axis=1,keepdims=True)-q.mean(axis=0)+grand)**2).sum()/((n-1)*(k-1))
icc=(subjects-residual)/(subjects+(k-1)*residual+k*(raters-residual)/n)
print('Reviewer means, ICC(A,1)',q.mean(axis=0),icc)
print('Reviewer differences',np.mean(q[:,1]-q[:,0]),np.std(q[:,1]-q[:,0],ddof=1))
# Actual size ranges after applying the ten source-based additions.
size=[]
for did,v in records.items():
    g=v['key']
    r=dict(id=did,view=g['diagram_type'],level=v['metadata']['complexity'])
    for name in ('actors','use_cases','classes','participants','messages','combined_fragments','functional_requirements'):
        if name in g:r[name]=len(g[name])
    size.append(r)
sizes=pd.DataFrame(size)
emit(sizes,'reference_sizes')
print(sizes.drop(columns='id').groupby(['view','level']).agg(['min','max']).to_string())
print('Empty and nonempty misses by model and diagram type')
print(df[df.joint].groupby(['model','view']).predicted_n.apply(lambda s:(s==0).sum()))
# Isolate the effect of a single enclosing pair of square brackets on guards.
def plain_guard(text):
    return text[1:-1].strip() if text.startswith('[') and text.endswith(']') else text
def plain_fragments(raw):
    v=normalize_sequence(raw)
    v['combined_fragments']=sorted(set((kind,plain_guard(a),plain_guard(b))
        for kind,a,b in v['combined_fragments']))
    return v
guard=[]
for row in df[df.view=='Sequence'].itertuples():
    r=records[row.id]
    detail=evaluate_sequence(plain_fragments(r['responses'][row.model]['parsed']),plain_fragments(r['key']))
    after=dims_sq(detail)['behavioral_understanding']
    guard.append(dict(id=row.id,model=row.model,before=row.behavioral,after=after,
        change=after-row.behavioral,composite_before=row.composite,
        composite_after=row.composite+(after-row.behavioral)/5))
guard=pd.DataFrame(guard)
emit(guard,'brackets')
print(guard[guard.change.ne(0)])
print(guard.groupby('model').mean(numeric_only=True).to_string())
z=guard.pivot(index='id',columns='model',values='after').round(12)
print('Behavior after bracket normalization:',friedmanchisquare(*z.to_numpy().T))

bstat,bp=friedmanchisquare(*z.to_numpy().T)
emit(pd.DataFrame([dict(n=len(z),chi2=bstat,p=bp,W=bstat/(2*len(z)),
    changed=int(guard.change.ne(0).sum()))]),'bracket_test')
diff=q[:,1]-q[:,0]
emit(pd.DataFrame([dict(diagrams=n,criteria_per_rater=len(crit),r1_mean=q[:,0].mean(),r2_mean=q[:,1].mean(),
    r1_sd=q[:,0].std(ddof=1),r2_sd=q[:,1].std(ddof=1),ICC_A1=icc,
    exact=int((diff==0).sum()),within_half=int((abs(diff)<=0.5+1e-12).sum()),
    mean_difference=diff.mean(),sd_difference=diff.std(ddof=1),
    lower=diff.mean()-1.96*diff.std(ddof=1),upper=diff.mean()+1.96*diff.std(ddof=1),
    actions_agree=int(left.action.eq(right.action).sum()),
    perceived_matches_assignment=int(left.assigned.eq(left.perceived).sum()))]),'review_summary')
print('Replay complete. Tables written to results/.')
def normalize_issue(value) -> str:
    text = str(value or "").strip().lower()
    if text in {"", "-", "none", "nan"}:
        return "No primary issue"
    if "complexity" in text:
        return "Complexity classification"
    if "text" in text or "label" in text or "legib" in text:
        return "Text/label legibility"
    if "clutter" in text or "density" in text:
        return "Visual clutter/density"
    if "spacing" in text or "alignment" in text or "layout" in text or "overlap" in text:
        return "Layout/spacing/alignment"
    if "arrow" in text or "line" in text or "cross" in text:
        return "Arrow/line clarity"
    if "notation" in text:
        return "UML notation"
    return "Other"


# Appendix E. Keep the original worksheet IDs as labels after verifying them against the case IDs.
rev['group']=rev.id.str.split('-').str[1]
rev['reason']=rev.issue.map(normalize_issue)
rev.groupby(['reason','reviewer']).size().unstack(fill_value=0).to_csv(O/'issues.csv')
r1,r2=[rev[rev.reviewer==i].set_index('id') for i in (1,2)]
r2=r2.loc[r1.index]
assert r1.view.equals(r2.view)
review_stats.run(Path.cwd())
lvs=['Low','Medium','High']
prior=(r1[crit]+r2[crit])/2
prior['mean']=(r1['mean']+r2['mean'])/2
prior['difference']=r2['mean']-r1['mean']
prior['absolute']=prior.difference.abs()
prior['r1_action']=r1.action
prior['r2_action']=r2.action
prior=prior.sort_values(['mean','absolute'],ascending=[True,False])
prior.to_csv(O/'review_priorities.csv',float_format='%.12g')
for lvl in lvs:
    z=df[df.complexity==lvl].pivot(index='id',columns='model',values='composite').round(12)
    print('Descriptive comparison within level',lvl,friedmanchisquare(*z.values.T))
print('Appendix E diagnostics complete.')
