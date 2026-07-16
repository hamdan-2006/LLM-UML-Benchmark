import csv,json
from pathlib import Path
def load_json(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def save_json(p,d):
 p=Path(p); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding="utf-8")
def write_csv(p,rows):
 p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
 if not rows: p.write_text("",encoding="utf-8"); return
 fields=[]
 for r in rows:
  for k in r:
   if k not in fields: fields.append(k)
 with p.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
