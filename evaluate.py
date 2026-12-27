#!/usr/bin/env python3
"""
Evaluation harness: Paperwork on autopilot.
Scores any extractor output against ground_truth.json:
 - field accuracy (exact match, case-insensitive for strings)
 - flag precision / recall / F1
Usage:
  python3 evaluate.py                 # runs built-in regex baseline
  python3 evaluate.py predictions.json  # score Patram workflow output
predictions.json format: {"case_id": {"fields": {...}, "flags": [...]}, ...}
"""
import json, re, sys, os
BASE=os.path.dirname(os.path.abspath(__file__))
GT=json.load(open(f"{BASE}/ground_truth.json"))

def baseline_extract(text):
    """Naive regex/keyword baseline - what Patram must beat."""
    def grab(pat, cast=str):
        m=re.search(pat,text,re.I)
        return cast(m.group(1).strip()) if m else None
    rent=grab(r"Monthly rent: Rs\. (\d+)",int)
    dep=grab(r"Security deposit: Rs\. (\d+)",int)
    fields={
      "landlord":grab(r"Landlord: (.+)"), "tenant":grab(r"Tenant: (.+)"),
      "rent_inr":rent,"deposit_inr":dep,
      "duration_months":grab(r"Term: (\d+) months",int),
      "notice_days":grab(r"Notice period: (\d+) days",int),
      "escalation_pct":grab(r"Rent escalation: (\d+)%",int),
      "stamp_attached":"e-stamp certificate enclosed" in text,
      "both_signed":"Tenant signature line is blank" not in text,
      "start_date":grab(r"from (\d{4}-\d{2}-\d{2})"),
      "end_date":grab(r"to (\d{4}-\d{2}-\d{2})"),
    }
    flags=[]
    if not fields["stamp_attached"]: flags.append("missing_stamp")
    if not fields["both_signed"]: flags.append("missing_signature")
    if fields["notice_days"] is None: flags.append("missing_notice_period")
    if fields["escalation_pct"] is None: flags.append("missing_escalation_clause")
    if rent is None: flags.append("blank_rent")
    if dep is None: flags.append("blank_deposit")
    if rent and dep and dep>3*rent: flags.append("deposit_above_3x_rent")
    if fields["duration_months"] and fields["duration_months"]>11: flags.append("duration_over_11_months_no_registration")
    if fields["start_date"] and fields["end_date"] and fields["end_date"]<fields["start_date"]: flags.append("date_inconsistency")
    if fields["end_date"] and fields["end_date"]<"2026-01-01": flags.append("expired_agreement")
    return {"fields":fields,"flags":flags}

def score(predictions):
    scored=GT["fields_scored"]; total=correct=0; per_field={f:[0,0] for f in scored}
    tp=fp=fn=0; rows=[]
    for case in GT["cases"]:
        pred=predictions.get(case["case_id"],{"fields":{},"flags":[]})
        c_correct=0
        for f in scored:
            exp,got=case["fields"].get(f),pred["fields"].get(f)
            ok=(str(exp).lower()==str(got).lower()) if isinstance(exp,str) else exp==got
            total+=1; per_field[f][1]+=1
            if ok: correct+=1; c_correct+=1; per_field[f][0]+=1
        exp_f,got_f=set(case["expected_flags"]),set(pred.get("flags",[]))
        tp+=len(exp_f&got_f); fp+=len(got_f-exp_f); fn+=len(exp_f-got_f)
        rows.append({"case_id":case["case_id"],"fields_correct":f"{c_correct}/{len(scored)}",
                     "expected_flags":sorted(exp_f),"predicted_flags":sorted(got_f)})
    prec=tp/(tp+fp) if tp+fp else 1.0; rec=tp/(tp+fn) if tp+fn else 1.0
    f1=2*prec*rec/(prec+rec) if prec+rec else 0
    return {"field_accuracy":round(correct/total,4),"fields":f"{correct}/{total}",
      "per_field":{f:f"{a}/{b}" for f,(a,b) in per_field.items()},
      "flag_precision":round(prec,4),"flag_recall":round(rec,4),"flag_f1":round(f1,4),
      "flag_counts":{"tp":tp,"fp":fp,"fn":fn},"rows":rows}

if __name__=="__main__":
    if len(sys.argv)>1:
        preds=json.load(open(sys.argv[1])); label=sys.argv[1]
    else:
        preds={c["case_id"]:baseline_extract(open(f"{BASE}/{c['file']}",encoding="utf-8").read()) for c in GT["cases"]}
        label="regex_baseline"
        json.dump(preds,open(f"{BASE}/results/baseline_predictions.json","w"),indent=2)
    result=score(preds); result["system"]=label
    out=f"{BASE}/results/{'baseline' if label=='regex_baseline' else 'patram'}_results.json"
    json.dump(result,open(out,"w"),indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2))
    print("Wrote",out)
