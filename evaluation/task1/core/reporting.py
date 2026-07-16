from collections import defaultdict
from evaluation.task1.core.io_utils import write_csv,save_json
from evaluation.task1.core.statistics import summarize_rows
def write_result_package(root,overall,uc,cl,sq,errs):
 write_csv(root/"results"/"overall_results.csv",overall); write_csv(root/"results"/"usecase_results.csv",uc); write_csv(root/"results"/"class_results.csv",cl); write_csv(root/"results"/"sequence_results.csv",sq)
 for t,n in [("UseCase","usecase"),("Class","class"),("Sequence","sequence")]: write_csv(root/"errors"/f"{n}_errors.csv",[e for e in errs if e.get("diagram_type")==t])
 common=["overall_score","structure_macro_f1","requirement_f1","unsupported_requirement_rate","elapsed_seconds","input_tokens","output_tokens","total_tokens"]
 save_json(root/"statistics"/"overall_statistics.json",summarize_rows(overall,common))
 for n,rows in [("usecase",uc),("class",cl),("sequence",sq)]:
  fields=sorted({k for r in rows for k,v in r.items() if isinstance(v,(int,float))}); save_json(root/"statistics"/f"{n}_statistics.json",summarize_rows(rows,fields))
 g=defaultdict(list)
 for r in overall:g[r["diagram_type"]].append(r["overall_score"])
 save_json(root/"task1_summary_v2.json",{"evaluated_cases":len(overall),"schema_validity_rate":sum(bool(r.get("schema_valid")) for r in overall)/len(overall) if overall else 0.0,"overall_mean_score":sum(r["overall_score"] for r in overall)/len(overall) if overall else 0.0,"mean_by_diagram_type":{k:sum(v)/len(v) for k,v in g.items()}})
