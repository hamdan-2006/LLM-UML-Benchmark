"""Independent rank, tie and multiplicity calculations for the model analyses."""
from math import erfc, exp, sqrt, isclose
from itertools import combinations
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd

if not __debug__:
    raise RuntimeError("Enable assertions")
root = Path(__file__).resolve().parent / "results"
def table(name):
    return pd.read_csv(root / (name + ".csv"), float_precision="round_trip")

def equal(a, b):
    assert isclose(a, b, abs_tol=1e-10, rel_tol=1e-10), (a,b)

def ranks(x):
    counts = Counter(x)
    lookup, offset = {}, 0
    for value, n in sorted(counts.items()):
        lookup[value] = offset + (n + 1) / 2
        offset += n
    return [lookup[v] for v in x]

def friedman(x):
    # Three models, two degrees of freedom. Use the permutation rank variance.
    r = np.array([ranks(row) for row in x]) - 2
    q = 2 * (r.sum(axis=0)**2).sum() / (r**2).sum()
    return q, exp(-q/2), q / (2*len(x))

def wilcoxon(x):
    y = x[x != 0]
    r = np.array(ranks(abs(y)))
    high = r[y>0].sum()
    low = r[y<0].sum()
    if len(y) <= 12:
        counts = Counter({0: 1})
        for rank in r:
            counts += Counter({i+int(2*rank): w for i,w in counts.items()})
        tail = sum(w for i,w in counts.items() if min(i, int(2*r.sum())-i) <= int(2*min(low,high)))
        return min(low,high), tail / 2**len(y)
    z = abs(high-low)/sqrt((r*r).sum())
    return min(low,high), erfc(z/sqrt(2))

def holm(raw):
    out, floor = {}, 0
    for k, key in enumerate(sorted(raw, key=raw.get)):
        floor = max(floor, min(1, (len(raw)-k)*raw[key]))
        out[key] = floor
    return out

data = table("key_comparison")
assert len(data)==270 and not data.duplicated(["model","id"]).any()
data = data.merge(table("cases")[["model","id","view","complexity","composite"]],
                  on=["model","id"],validate="one_to_one")
assert np.allclose(data.composite, data.corrected,rtol=0,atol=1e-12)
data["composite"]=data.corrected
for field in ["structural","relationship","behavioral","functional"]:
    data[field] = data["corrected_"+field+"_understanding"]
assert (data.delta > 1e-12).sum()==28 and (data.delta < -1e-12).sum()==2
tests=table("friedman")
pairs=table("paired")
assert len(tests)==15 and len(pairs)==45
def compare_pairs(z,block):
    assert len(block)==3
    raw={}
    for a,b in combinations(z.columns,2):
        row=block[(block.a==a)&(block.b==b)].iloc[0]
        delta=(z[a]-z[b]).to_numpy().round(12)
        w,p=wilcoxon(delta)
        assert row.nonzero==np.count_nonzero(delta)
        equal(row.W,w)
        equal(row.p,p)
        equal(row.delta,delta.mean())
        raw[(a,b)]=p
    adjusted=holm(raw)
    for t in block.itertuples():
        equal(t.adjusted,adjusted[t.a,t.b])

view_p={}
for t in tests.itertuples():
    frame=data
    if t.analysis.startswith("Level "):
        frame=data[data.complexity==t.analysis[6:]]
    elif t.analysis not in ("Pooled","Scenario"):
        frame=data[data.view==t.analysis]
    key="scenario" if t.analysis=="Scenario" else "id"
    z=frame.groupby([key,"model"])[t.outcome].mean().unstack().round(12)
    assert z.shape==(t.n,3) and z.notna().all().all()
    q,p,w=friedman(z.to_numpy())
    equal(t.chi2,q)
    equal(t.p,p)
    equal(t.W,w)
    if not pd.isna(t.p_across_views):
        view_p[t.analysis]=p
    compare_pairs(z,pairs[(pairs.analysis==t.analysis)&(pairs.outcome==t.outcome)])
assert len(view_p)==3
for key,p in holm(view_p).items():
    equal(tests[(tests.analysis==key)&(tests.outcome=="composite")].iloc[0].p_across_views,p)
for (version,key),block in table("test_comparison").groupby(["version","block"]):
    z=data.groupby([key,"model"])[version].mean().unstack().round(12)
    q,p,w=friedman(z.to_numpy())
    equal(block.iloc[0].chi2,q)
    equal(block.iloc[0].p_omnibus,p)
    compare_pairs(z,block)
print("Verified 15 Friedman tests, 45 paired tests, Holm adjustments and both versions of the pooled and scenario comparisons.")


# Independently reconstruct Table C2 from diagram scores. For strict_format,
# re-average the content dimensions with a zero format term on failed parses.
variants = table("sensitivity_cases").set_index(["id", "model"]).sort_index()
original = data.set_index(["id", "model"]).sort_index()
parsed = table("cases").set_index(["id", "model"]).sort_index()
assert variants.index.equals(original.index) and variants.index.equals(parsed.index)
direct = parsed.direct
assert (direct == variants.parse_method.eq("direct")).all() and direct.sum() == 224
content = original[["structural", "relationship", "behavioral", "functional"]]
strict = (content.sum(axis=1) + original.corrected_representation_quality.where(direct, 0))
strict = strict / (content.count(axis=1) + 1)
assert np.allclose(strict, variants.strict_format, atol=1e-12, rtol=0)
alternatives = table("sensitivity_tests")
contrasts = table("sensitivity_pairs")
assert len(alternatives) == alternatives.rule.nunique() == 14 and len(contrasts) == 42
for t in alternatives.itertuples():
    x = variants.reset_index().groupby(["scenario", "model"])[t.rule].mean().unstack().round(12)
    assert x.shape == (30, 3) and x.notna().all().all()
    assert (abs(variants[t.rule] - original.composite) > 1e-12).sum() == t.changed
    for expected, value in zip((t.chi2, t.p, t.W), friedman(x.to_numpy()), strict=True):
        equal(expected, value)
    compare_pairs(x, contrasts[contrasts.rule == t.rule])
print("Checked 14 scenario scoring conditions, 42 contrasts and all strict-format composites.")
