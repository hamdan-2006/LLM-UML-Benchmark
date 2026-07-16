from collections import Counter
def diff_items(pred,gold,diagram_id,category,diagram_type):
 rows=[]; p,g=Counter(pred),Counter(gold)
 for item,n in (g-p).items():
  rows += [{"diagram_id":diagram_id,"diagram_type":diagram_type,"category":category,"error_type":"false_negative","expected":repr(item),"predicted":""} for _ in range(n)]
 for item,n in (p-g).items():
  rows += [{"diagram_id":diagram_id,"diagram_type":diagram_type,"category":category,"error_type":"false_positive","expected":"","predicted":repr(item)} for _ in range(n)]
 return rows
