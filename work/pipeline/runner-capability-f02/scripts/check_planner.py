"""Replays an empty/default v7 state; never writes to the imported project or issues a receipt."""
import argparse, json, subprocess, sys
from pathlib import Path
def run(dot,*args):
    return json.loads(subprocess.check_output([sys.executable,"-B",str(dot),*args],cwd=dot.parent,text=True,encoding="utf-8"))
def main():
    ap=argparse.ArgumentParser();ap.add_argument("root",type=Path);ap.add_argument("output",type=Path);a=ap.parse_args()
    dot=(a.root/"DOT-FPS-Production-v7"/"dot.py").resolve()
    cli={"pilot":["--json"],"next":["--next"],"concrete":["concrete","--next"],"family":["--inspect","yard.qa_concrete"],"runner":["--inspect","F02"],"cards":["--cards"],"all":["all","--graph"]}
    out={k:run(dot,*args) for k,args in cli.items()}
    p=out["pilot"];ready=out["next"];con=out["concrete"];row=out["family"]["stage"]
    result={"command_args":cli,"state":"No --state supplied; authoritative default. No draft or receipt is written.","pilot":{"planned":p["planned"],"accepted":p["accepted"],"reference_gaps":len(p["reference_gaps"]),"card_count":len(out["cards"]),"all_family_count":len(out["all"]),"published":p["published"],"review_complete":p["review_complete"],"ready":[{k:r[k] for k in ("id","actor","scope","input_pin","input_version","requires","human","action")} for r in ready]},
            "standalone_concrete":{k:con[0][k] for k in ("id","actor","checkpoint","input_pin","input_version","completed","total","action","requires")},
            "held_analogy":{"id":row["id"],"title":row["title"],"requires":row["requires"],"blockers":p["waiting"][row["id"]],"cards":row["cards"],"human":row["human"],"dispatch":out["family"]["dispatch"],"future_consumers":out["family"]["affected"],"scope":"Freight A first-site part reconciliation; this is not a Relay job or approval."},
            "f02":{"procedure":out["runner"]["stage"]["procedure"],"counterexample":out["runner"]["stage"]["challenge"],"dispatch":out["runner"]["dispatch"],"files":out["runner"]["stage"]["files"]},
            "waiting_immediate":{"F03":p["waiting"]["F03"],"F04":p["waiting"]["F04"],"concrete.intake":p["waiting"]["concrete.intake"],"yard.k_survey":p["waiting"]["yard.k_survey"],"yard.k_fit":p["waiting"]["yard.k_fit"],"yard.k_view":p["waiting"]["yard.k_view"]}}
    assert [r["id"] for r in ready]==["F01","F02"] and (p["planned"],len(p["reference_gaps"]),p["accepted"])==(385,78,0)
    assert (len(out["cards"]),len(out["all"]))==(1179,540)
    assert con[0]["id"]=="concrete.intake" and con[0]["checkpoint"]=="01/A01"
    assert set(row["requires"])=={"yard.k_fit","yard.k_view"} and set(p["waiting"][row["id"]]["prerequisites"])==set(row["requires"])
    assert not p["published"] and not p["review_complete"] and not out["family"]["dispatch"]
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,sort_keys=True);f.write("\n")
    print("REPLAY_OK",p["planned"],p["accepted"],len(p["reference_gaps"]),[r["id"] for r in ready],con[0]["checkpoint"],row["requires"])
if __name__=="__main__":main()
