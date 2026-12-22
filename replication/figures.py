"""Create publication figures at 6.4 inches wide, with no external services."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt, ticker, lines
from matplotlib.colors import Normalize
os.chdir(Path(__file__).resolve().parent)
D=Path('figures')
D.mkdir(exist_ok=True)
mpl.rcParams.update({'font.family':['Liberation Sans','DejaVu Sans'],'font.size':9,
    'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.55,
    'axes.edgecolor':'#42515b','axes.labelcolor':'#132532','text.color':'#132532',
    'xtick.color':'#243845','ytick.color':'#243845','xtick.labelsize':8.5,'ytick.labelsize':8.5,
    'xtick.major.size':2.5,'ytick.major.size':2.5,'xtick.major.width':.55,'ytick.major.width':.55,
    'legend.fontsize':9,'legend.frameon':False,'axes.labelsize':9,'axes.labelpad':4,'axes.axisbelow':True,
    'grid.color':'#d4dde1','grid.linewidth':.45,'lines.solid_capstyle':'round','pdf.fonttype':42})
models=['claude','gemini','openai']
labels=['Claude Sonnet 5','Gemini 3.1 Pro Preview','GPT-4.1']
short=['Claude','Gemini','GPT-4.1']
col=['#00649c','#bd5006','#423458']
sym=['o','^','s']
ls=['-','--',':']
lv=['Low','Medium','High']
views=['UseCase','Class','Sequence']
vn=['Use case','Class','Sequence']
d=pd.read_csv('results/cases.csv')
rev=pd.read_csv('inputs/reviews.csv')
rev['mean']=rev[['c'+str(i) for i in range(1,13)]].mean(axis=1)
def fig(h):
    return plt.figure(figsize=(6.4,h))
def legend(f,style=False):
    handles=[lines.Line2D([],[],marker=sym[i],color=col[i],lw=1.25,ms=5,ls=ls[i] if style else 'None',label=labels[i]) for i in range(3)]
    f.legend(handles=handles,ncols=3,loc='upper center',bbox_to_anchor=(.515,1.015),columnspacing=1.4,handlelength=1.8 if style else 1.0,handletextpad=.45)
def tag(f,x,y,t):
    f.text(x,y,t,fontsize=11,fontweight='bold',va='top',ha='left')
def save(f,name):
    f.savefig(D/(name+'.png'),dpi=340,facecolor='white',pil_kwargs={'compress_level':9})
    f.savefig(D/(name+'.pdf'),facecolor='white',metadata={'CreationDate':None,'ModDate':None})
    plt.close(f)
def dot(a,z,yl,xl,lim,ticks):
    y=np.arange(len(yl))[::-1]
    a.set_yticks(y,yl)
    a.set_ylim(-.54,len(y)-.46)
    a.set_xticks(ticks)
    a.set_xlim(*lim)
    a.set_xlabel(xl)
    a.grid(axis='x')
    a.spines['left'].set_visible(False)
    a.tick_params(axis='y',length=0,pad=6)
    for i in range(3):
        a.scatter(z[:,i],y+(.21-i*.21),s=21,marker=sym[i],color=col[i],zorder=3)
def lineset(a,z,x,yl,yt,ylim):
    for i in range(3):a.plot(x,z[:,i],marker=sym[i],ls=ls[i],color=col[i],ms=4.8,lw=1.3)
    a.set_ylabel(yl)
    a.set_yticks(yt)
    a.set_ylim(*ylim)
    a.grid(axis='y')
def matrix(key,colname,order):
    return d.groupby([key,'model'])[colname].mean().unstack().loc[order,models].values
f=fig(2.85)
a=f.add_axes([.225,.18,.735,.68])
legend(f)
cols=['structural','relationship','behavioral','functional','representation','composite']
dot(a,d.groupby('model')[cols].mean().loc[models].values.T,
    ['Structure','Relationships','Behavior','Requirements','Representation','Composite'],
    'Mean score (0–1)',(-.018,1.022),np.arange(0,1.01,.2))
a.axhline(.5,color='#9daeb7',lw=.65)
save(f,'profile')
import json
from matplotlib.patches import Rectangle, FancyArrowPatch
def box(ax, x,y,w,h,head,detail,blue=False):
    fill='#e3eff7' if blue else '#f4f6f7'
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fill,edgecolor='#99aeb8',lw=.65))
    ax.text(x+w*.5,y+h*.68,head,ha='center',va='center',size=9.3,weight='bold',color='#104663')
    ax.text(x+w*.5,y+h*.30,detail,ha='center',va='center',size=8.6)
def arrow(ax,x,y,X,Y):
    ax.add_patch(FancyArrowPatch((x,y),(X,Y),arrowstyle='-|>',mutation_scale=9,linewidth=.95,color='#496575',shrinkA=0,shrinkB=.3))
def canvas(h):
    f=fig(h);a=f.add_axes([0,0,1,1]);a.set(xlim=(0,6.4),ylim=(0,h));a.axis('off');return f,a
f,a=canvas(2.42)
box(a,.04,1.84,6.32,.53,'30 systems analysis scenarios','One Use Case, one Class and one Sequence diagram per scenario',True)
for j,(head,txt) in enumerate([('PlantUML source','Text for each diagram'),('Rendered image','Input for the model'),('Benchmark metadata','Scenario, view and level')]):
    x=.04+2.145*j
    box(a,x,1.01,2.03,.56,head,txt);arrow(a,x+1.015,1.835,x+1.015,1.59);arrow(a,x+1.015,1.0,x+1.015,.75)
box(a,.04,.09,6.32,.64,'90 benchmark cases','Source, image and metadata plus a reference answer, schema, prompt and evaluation settings',True)
save(f,'01')
f,a=canvas(1.8)
for j,(h,s) in enumerate([('Diagram and prompt','One image and the same\ninstructions per view'),('Model response','Save raw text, then parse\nand record any recovery'),('Schema and scoring','Validate the object, then\ncompare with the reference')]):
    x=.02+j*2.23;box(a,x,.92,1.89,.8,h,s,j==1)
    if j<2:arrow(a,x+1.91,1.32,x+2.215,1.32)
arrow(a,3.2,.91,3.2,.655)
box(a,.02,.05,6.35,.59,'Archived records','Prompt, schema, image hash, response, parsed object, validation status, runtime and token counts')
save(f,'03')
records=json.loads(Path('inputs/records.json').read_text(encoding='utf-8'))
msg=records['SQ001']['responses']['claude']['parsed']['messages'][1]
f,a=canvas(1.78)
a.add_patch(Rectangle((.04,.06),3.72,1.66,color='#edf3f6',lw=0))
for i,line in enumerate(json.dumps(msg,indent=2).splitlines()):
    y=1.58-i*.228
    a.text(.18,y,line,family='DejaVu Sans Mono',fontsize=8.7,va='center')
    if i in range(1,6):
        a.plot([3.77,4.0],[y,y],lw=.8,color='#7190a0')
        a.text(4.07,y,('Order in the interaction','Sending participant','Receiving participant','Operation and argument','Kind of message')[i-1],fontsize=9,va='center')
save(f,'04')
f,a=canvas(2.22)
box(a,.025,1.70,6.35,.48,'Parsed response and reference','Score each applicable dimension on a scale from 0 to 1',True)
for i,(h,s) in enumerate([('Structure','Element F1'),('Relationships','Link F1'),('Behavior','Sequence only'),('Function','Requirement F1'),('Representation','Format checks')]):
    x=.025+i*1.28
    box(a,x,.84,1.23,.58,h,s);arrow(a,x+.615,1.695,x+.615,1.44);arrow(a,x+.615,.835,x+.615,.59)
box(a,.025,.04,6.35,.53,'Composite UUAF score','Average four dimensions for Use Case and Class diagrams and five for Sequence diagrams',True)
save(f,'05')
def single(x,lab,lims,ticks,h,out,digits):
    f=fig(h);a=f.add_axes([.255,.30,.71,.66])
    a.set_yticks([2,1,0],labels)
    for j,v in enumerate(x):
        a.hlines(2-j,lims[0],v,color=col[j],lw=1.1)
        a.plot(v,2-j,marker=sym[j],color=col[j],ms=5)
        a.annotate(f'{v:.{digits}f}',(v,2-j),xytext=(7,0),textcoords='offset points',va='center',size=9)
    a.set_ylim(-.5,2.5);a.set_xlim(lims);a.set_xticks(ticks);a.set_xlabel(lab);a.grid(axis='x')
    save(f,out)
g=d.groupby('model').mean(numeric_only=True).loc[models]
single(g.composite.values,'Mean composite score (0–1)',(0,1),np.arange(0,1.01,.2),1.88,'06',3)
single(g.seconds.values,'Mean elapsed time per diagram (s)',(0,22),[0,5,10,15,20],1.96,'C2',2)
f=fig(2.38);a=f.add_axes([.20,.235,.76,.59]);legend(f)
dot(a,matrix('view','composite',views),vn,'Mean composite score (0–1)',(.56,.91),np.arange(.60,.91,.05))
save(f,'08')
f=fig(2.43);legend(f,True);a=f.add_axes([.132,.24,.84,.56])
lineset(a,matrix('complexity','composite',lv),lv,'Mean composite score (0–1)',np.arange(.70,.88,.04),(.70,.865))
a.set_xlim(-.15,2.15);a.set_xlabel('Assigned scenario complexity')
save(f,'09')
f=fig(2.26);a=f.add_axes([.22,.26,.75,.7])
for j,m in enumerate(models):
    v=d[d.model.eq(m)].composite
    a.boxplot(v,positions=[2-j],orientation='horizontal',widths=.42,whis=(0,100),showfliers=False,boxprops=dict(color=col[j]),medianprops=dict(color='black'),whiskerprops=dict(color=col[j]),capprops=dict(color=col[j]))
    a.plot(v.mean(),2-j,marker=sym[j],color=col[j],ms=5)
a.set_yticks([2,1,0],labels,fontsize=8)
a.set_xlim(.40,1.022);a.set_xlabel('Composite score per diagram (0–1)');a.grid(axis='x')
save(f,'C1')
def dumb(name,vals,lab,xlab,xmax,lab2,scale=1,h=2.4):
    f=fig(h);a=f.add_axes([.27,.55/h,.695,1-1.02/h])
    y=np.arange(len(lab))[::-1]
    a.set_yticks(y,lab)
    a.set_ylim(-.56,len(lab)-.44)
    a.set_xlim(-.018*xmax,xmax);a.set_xlabel(xlab);a.grid(axis='x')
    for j in range(len(lab)):a.hlines(y[j],*sorted(vals[j]),lw=1,color='#748894')
    for j,l in enumerate(lab2):
        a.scatter(vals[:,j],y,marker=sym[j],color=col[j],s=24,label=l,zorder=3)
    f.legend(loc='upper center',ncols=2,bbox_to_anchor=(.55,1.025))
    save(f,name)
dumb('C3',g[['input','output']].values,labels,'Mean number of tokens per diagram (tokens)',1400,['Input tokens','Output tokens'])
dumb('C5',pd.read_csv('results/highest.csv').set_index('model').loc[models,['sole','shared']].values,labels,'Diagrams with the highest score (count)',28,['Sole first place','Shared first place'])
f=fig(2.75);legend(f);a=f.add_axes([.124,.202,.84,.647])
for j,m in enumerate(models):
    sub=d[d.model.eq(m)]
    a.scatter(sub.seconds,sub.composite,color=col[j],s=15,alpha=.79,marker=sym[j],linewidth=.22,edgecolors='white')
a.set_xlim(-.8,70);a.set_ylim(.42,1.02);a.grid(axis='y')
a.set_ylabel('Composite score (0–1)');a.set_xlabel('Elapsed time per diagram (s)')
save(f,'C6')
f=fig(2.5)
legend(f)
a=f.add_axes([.216,.218,.738,.619])
dot(a,matrix('view','functional',views),vn,'Mean requirement F1 (0–1)',(-.017,.635),np.arange(0,.61,.1))
save(f,'req')
f=fig(2.33)
for j,m in enumerate(models):
    a=f.add_axes([.13+j*.286,.26,.239,.53])
    tag(f,.01+j*.317,.975,'ABC'[j])
    g=d[d.model.eq(m)].pivot_table(index='view',columns='complexity',values='composite').loc[views,lv]
    f.text(.25+j*.286,.90,short[j],ha='center',va='center',fontsize=9,fontweight='bold')
    a.imshow(g,cmap='cividis',aspect='auto',vmin=.54,vmax=.95)
    for (y,x),v in np.ndenumerate(g.values):a.text(x,y,f'{v:.3f}',ha='center',va='center',fontsize=8.4,color='white' if v<.757 else 'black')
    a.set_yticks(range(3),vn if j==0 else ['']*3)
    a.set_xticks(range(3),lv)
    for side in a.spines.values():side.set_visible(False)
    a.tick_params(length=0,pad=4,labelsize=8)
f.text(.53,.025,'Assigned complexity',ha='center',fontsize=9)
save(f,'strata')
f=fig(2.45);a=f.add_axes([.34,.242,.62,.61]);legend(f)
v=d.groupby('model')[['direct','direct_and_schema','schema','complete']].sum().loc[models].T.values
dot(a,v,['Parsed directly','Direct and schema compliant','Schema compliant after recovery','All required top-level fields'],'Responses per model (count out of 90)',(0,92),[0,15,30,45,60,75,90])
save(f,'C8')
f=fig(3.21);legend(f);a=f.add_axes([.122,.186,.86,.64])
frame=pd.read_csv('results/scenarios.csv').pivot(index='scenario',columns='model',values='composite')
for i,m in enumerate(models):
    a.scatter(np.arange(1,31)+(i-1)*.17,frame[m],color=col[i],marker=sym[i],s=17,zorder=4)
for i in (10.5,20.5):a.axvline(i,ls='--',lw=.7,color='#8696a0')
for i,l in enumerate(lv):a.text(5.5+i*10,.961,l,ha='center',size=9,weight='bold')
a.set_xlim(.3,30.7);a.set_ylim(.58,.99);a.set_xticks([1,5,10,11,15,20,21,25,30]);a.set_yticks([.6,.7,.8,.9])
a.set_ylabel('Three-view mean score (0–1)');a.set_xlabel('Scenario number (CASE001–CASE030)');a.grid(axis='y')
save(f,'C9')
# Appendix E. Reviewer 2 finalized an AI-assisted assessment.
reviewer_names={1:"Reviewer 1",2:"Reviewer 2"}
assert set(rev.reviewer)==set(reviewer_names)
assert rev.groupby("reviewer").id.nunique().eq(90).all()
crit=['c'+str(i) for i in range(1,13)]
clabs=['Complexity fit','Layout readability','Label legibility','Arrow clarity','Relationship correctness','UML notation','Clutter management','Spacing and alignment','Content coherence','Teaching suitability','Key interpretability','Overall quality']
r1,r2=[rev[rev.reviewer==i].set_index('id').sort_index() for i in [1,2]]
def revleg(f):
    f.legend(ncols=2,loc='upper center',bbox_to_anchor=(.56,1.02),columnspacing=2)
f=fig(3.67);a=f.add_axes([.276,.139,.69,.76])
ci=pd.read_csv('results/review_criterion_intervals.csv')
for i in range(2):
    rr=ci[ci.reviewer==i+1].set_index('criterion').loc[crit]
    mu=rr['mean'].to_numpy()
    err=np.vstack([mu-rr.lower.to_numpy(),rr.upper.to_numpy()-mu])
    assert err.min()>=-1e-10
    a.errorbar(mu,np.arange(12)[::-1]+.13-i*.26,xerr=err.clip(min=0),color=col[i],fmt=sym[i],ms=4.2,capsize=1.6,lw=.9,label=reviewer_names[i+1])
a.set_yticks(np.arange(12)[::-1],clabs,fontsize=8.3);a.set_xlim(3.31,5.05);a.grid(axis='x')
a.set_xlabel('Mean criterion rating (1–5 points)');revleg(f);save(f,'E1')
def tiles(a,values,xnames,ynames,vmin,vmax,prec=2,fs=8.6):
    a.imshow(values,cmap='cividis',vmin=vmin,vmax=vmax,aspect='auto')
    for (i,j),val in np.ndenumerate(values):
        a.text(j,i,format(val,'.'+str(prec)+'f'),fontsize=fs,ha='center',va='center',color='white' if val< vmin+.48*(vmax-vmin) else '#111111')
    a.set_xticks(range(len(xnames)),xnames);a.set_yticks(range(len(ynames)),ynames)
    a.tick_params(length=0,pad=4,labelsize=8)
    for s in a.spines.values():s.set_visible(False)
vns=['Use Case','Class','Sequence']
f=fig(2.12)
for i,r in enumerate([r1,r2]):
    tag(f,.007+i*.50,.975,'AB'[i])
    f.text(.055+.50*i,.96,reviewer_names[i+1],fontsize=9,va='top',ha='left')
    a=f.add_axes([.145+i*.5,.30,.337,.48])
    tiles(a,r.pivot_table(index='view',columns='assigned',values='mean').loc[vns,lv].values,lv,vn,3.35,5)
    a.set_xlabel('Assigned complexity')
save(f,'E2')
f=fig(2.48)
for i,(name,groups) in enumerate([('assigned',lv),('view',vns)]):
    a=f.add_axes([.112+.5*i,.215,.36,.58]);tag(f,.007+.5*i,.935,'AB'[i])
    for j,r in enumerate([r1,r2]):
        for k,u in enumerate(groups):
            vals=r[r[name]==u]['mean'].values
            x=k+(j-.5)*.35
            a.boxplot(vals,positions=[x],widths=.27,whis=(0,100),showfliers=False,
                boxprops=dict(color=col[j]),whiskerprops=dict(color=col[j]),capprops=dict(color=col[j]),medianprops=dict(color='#14191a'))
            a.plot(x,vals.mean(),color=col[j],marker=sym[j],ms=4,label=reviewer_names[j+1] if k==i==0 else None)
    a.set_xticks([0,1,2],lv if i==0 else vn,fontsize=8)
    a.set_yticks([3.25,3.75,4.25,4.75,5]);a.set_ylim(3.2,5.08);a.set_xlim(-.56,2.56)
    a.set_xlabel(['Assigned complexity','UML diagram type'][i]);a.set_ylabel('Quality rating (1–5 points)');a.grid(axis='y')
f.legend(ncols=2,loc='upper center',bbox_to_anchor=(.30,1.02),columnspacing=.95,handletextpad=.2,fontsize=8.5);save(f,'E3')
z=rev.pivot(index='id',columns='reviewer',values='mean')
x=z.mean(axis=1);y=z[2]-z[1]
for i in [0,1]:
    f=fig(2.72);a=f.add_axes([.124,.207,.845,.642]);a.grid(axis='y')
    for j,v in enumerate(vns):
        take=r1.view.eq(v)
        a.scatter((z[1] if i==0 else x)[take],(z[2] if i==0 else y)[take],color=col[j],marker=sym[j],alpha=.76,s=19,edgecolor='white',linewidth=.18,label=vn[j])
    f.legend(ncols=3,loc='upper center',bbox_to_anchor=(.54,1.017))
    if i==0:
        a.plot([3.15,5.08],[3.15,5.08],ls='--',color='#4e5c66',lw=.88)
        a.set_xlim(3.16,5.06);a.set_ylim(3.16,5.08);a.set_yticks([3.25,3.75,4.25,4.75,5])
        a.set_xlabel('Reviewer 1 mean (1–5 points)');a.set_ylabel('Reviewer 2 mean (1–5 points)')
    else:
        a.set_xlabel('Paired mean (1–5 points)');a.set_ylabel('Reviewer 2 − Reviewer 1 (points)',fontsize=8.25)
        a.set_ylim(-.62,.86);a.set_yticks([-.5,0,.5,.75]);a.set_xlim(3.42,5.28)
        for k in [-1.96,0,1.96]:
            val=y.mean()+k*y.std()
            a.hlines(val,3.41,5.04,color='#53656e',ls='--' if k else '-',lw=.9)
            a.text(5.07,val,f'{val:+.2f}',size=8.4,va='center')
    save(f,'E'+str(4+i))
c=pd.read_csv('results/review_criteria.csv');k=pd.read_csv('results/agreement_items.csv')
f=fig(3.43);a=f.add_axes([.28,.155,.692,.71]);ys=np.arange(12)[::-1]
for j,(vals,lab) in enumerate([(k.kappa,'Weighted kappa'),(c.exact,'Exact agreement'),(c.within_one,'Within one point')]):
    a.scatter(vals,ys+.18-.18*j,color=col[j],marker=sym[j],s=17,label=lab)
a.set_yticks(ys,clabs,fontsize=8.1);a.grid(axis='x');a.set_xlim(-.12,1.04);a.set_xlabel('Weighted kappa (−1 to 1) or agreement proportion (0–1)')
f.legend(ncols=3,loc='upper center',bbox_to_anchor=(.51,1.012),columnspacing=.85,handletextpad=.19,fontsize=8.5)
save(f,'E6')
f=fig(2.38)
for i in [0,1]:
    tag(f,.01+.5*i,.99,'AB'[i]);a=f.add_axes([.157+i*.50,.24,.326,.59])
    xx=r1.assigned if not i else r1.perceived
    g=pd.crosstab(xx,r2.perceived).loc[lv,lv]
    tiles(a,g.values,lv,lv,0,36,0)
    a.set_xlabel('Reviewer 2 complexity',fontsize=8.5);a.set_ylabel(['Assigned complexity','Reviewer 1 complexity'][i],fontsize=8.5)
save(f,'E7')
f=fig(2.4)
tag(f,.009,.98,'A');tag(f,.513,.98,'B')
a=f.add_axes([.114,.23,.35,.56]);b=f.add_axes([.682,.23,.298,.56])
ac=pd.crosstab(r1.action,r2.action)
tiles(b,ac.values,ac.columns,ac.index,0,64,0)
b.set_xlabel('Reviewer 2 decision',fontsize=8.5);b.set_ylabel('Reviewer 1 decision',fontsize=8.5)
for j,r in enumerate([r1,r2]):
    z=r.action.eq('Revise').groupby(r.assigned).mean().loc[lv]*100
    a.scatter(np.arange(3)+.06*(j-.5),z,marker=sym[j],s=22,label=reviewer_names[j+1],color=col[j])
a.set_xticks(range(3),lv,fontsize=8);a.set_xlim(-.35,2.35);a.set_ylim(-5,80);a.set_yticks([0,25,50,75]);a.set_xlabel('Assigned complexity')
a.set_ylabel('Recommended for revision (%)',fontsize=8.1);a.grid(axis='y');f.legend(ncols=2,loc='upper center',bbox_to_anchor=(.277,1.018),columnspacing=.75,handletextpad=.2,fontsize=8.3);save(f,'E8')
u=pd.read_csv('results/issues.csv').set_index('reason')
assert list(u.columns)==['1','2']
assert list(u.index)==['Arrow/line clarity','Complexity classification','Layout/spacing/alignment','No primary issue','Text/label legibility','Visual clutter/density']
dumb('E9',u.values,['Arrow clarity','Complexity','Layout and spacing','No primary issue','Label legibility','Clutter and density'],'Diagrams (count out of 90)',75,['Reviewer 1','Reviewer 2'],h=2.68)
f=fig(2.65);a=f.add_axes([.118,.242,.85,.525])
z=pd.read_csv('results/review_groups.csv').set_index('group')
assert list(z.columns)==['1','2']
z['avg']=z.mean(axis=1)
z=pd.concat([z[z.index.str.startswith(v)].sort_values('avg') for v in 'LMH'])
for j in range(2):
    a.plot(np.arange(30),z[str(j+1)],color=col[j],marker=sym[j],ms=3.1,lw=.88,linestyle=ls[j],label=reviewer_names[j+1])
for j in [9.5,19.5]:a.axvline(j,ls=':',lw=.9,color='#43595e')
for i,l in enumerate(lv):a.text(4.5+i*10,5.14,l,ha='center',va='bottom',size=8.5,weight='bold')
a.set_ylim(3.4,5.12);a.set_xlim(-.55,29.55);a.set_xticks(np.arange(30),z.index,rotation=90,fontsize=7.6)
a.set_ylabel('Mean quality (1–5 points)');a.set_xlabel('Scenario ID, ordered by paired mean within each complexity level')
a.grid(axis='y');revleg(f);save(f,'E10')
f=fig(3.21)
a=f.add_axes([.145,.17,.813,.793])
ranked=pd.read_csv('results/review_priorities.csv').set_index('id')
# Rank the exact sums of 24 scores. Retain all ties at the 15th observation.
totals=(ranked[crit].sum(axis=1)*2).round().astype(int)
cutoff=totals.nsmallest(15).max()
g=ranked[totals<=cutoff]
assert len(g)==16 and set(totals.index[totals==cutoff])=={'SQ-H01','CL-H10','SQ-H10'}
tiles(a,g[crit].values,[str(i) for i in range(1,13)],g.index,1.9,5,1,8)
a.set_xlabel('Rubric criterion number in Table E2 (ratings from 1 to 5)')
save(f,'E11')
