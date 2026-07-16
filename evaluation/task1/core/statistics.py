import math,statistics
def describe(vals):
 d=[float(x) for x in vals]
 if not d:return {"n":0,"mean":None,"median":None,"std_dev":None,"minimum":None,"maximum":None,"ci95_low":None,"ci95_high":None}
 n=len(d); m=statistics.fmean(d); sd=statistics.stdev(d) if n>1 else 0.0; mar=1.96*sd/math.sqrt(n) if n>1 else 0.0
 return {"n":n,"mean":m,"median":statistics.median(d),"std_dev":sd,"minimum":min(d),"maximum":max(d),"ci95_low":m-mar,"ci95_high":m+mar}
def summarize_rows(rows,fields): return {f:describe(r[f] for r in rows if isinstance(r.get(f),(int,float))) for f in fields}
