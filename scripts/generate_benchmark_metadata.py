import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def load(p):return json.loads(p.read_text(encoding="utf-8"))
def main():
 rows=[]
 for group in sorted((ROOT/"benchmark"/"cases").iterdir()):
  if not group.is_dir():continue
  for case in sorted(group.iterdir()):
   if not case.is_dir():continue
   did=case.name; g=load(case/"task1_gold.json"); m=load(case/"metadata.json"); row={"diagram_id":did,"common_case_id":m.get("common_case_id"),"diagram_type":m.get("diagram_type"),"domain":m.get("domain"),"complexity":m.get("complexity"),"num_requirements":len(g.get("functional_requirements",[]))}
   if did.startswith("UC"): e=len(g.get("actors",[]))+len(g.get("use_cases",[])); r=sum(len(g.get(k,[])) for k in ["associations","include_relationships","extend_relationships","generalizations"])
   elif did.startswith("CL"): e=len(g.get("classes",[])); r=len(g.get("relationships",[]))
   else:e=len(g.get("participants",[])); r=len(g.get("messages",[]))
   row.update({"num_entities":e,"num_relationships":r,"structural_density":r/e if e else 0.0}); rows.append(row)
 out=ROOT/"benchmark"/"metadata"/"task1_metadata.csv"; out.parent.mkdir(parents=True,exist_ok=True)
 with out.open("w",newline="",encoding="utf-8") as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(f"Metadata rows created: {len(rows)}"); print(f"Saved: {out}")
if __name__=="__main__":main()
