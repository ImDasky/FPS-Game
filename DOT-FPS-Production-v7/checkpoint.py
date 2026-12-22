"""Take one inherited step. Emits a NEW state to stdout. Never issues an approval."""
import argparse,copy,json
from pathlib import Path
import dot
def advance(plan,state,task,checkpoint,input_pin,record,reason=None):
    step=next((t for t in dot.packets(plan,state) if t['id']==task),None)
    dot.require(step and step['action']=='one_checkpoint','No open card for this lane')
    dot.require(step['input_pin']==input_pin and step['checkpoint']==checkpoint,'Changed packet or wrong card')
    dot.require(step['input_version']!='unversioned' and step['input_version'].strip(),'Pin input versions before work')
    item=dict(result='pass' if reason is None else 'not_applicable',record=record,reason=reason or '')
    dot.validate_card(item)
    if checkpoint.startswith(('03.2/','03.3/','03.4/','03.5/')):dot.require(reason is None,'Explicit absence control required')
    updated=copy.deepcopy(state)
    work=updated.setdefault('work',{})
    if work.get(task,{}).get('input_pin')!=input_pin:work[task]=dict(input_pin=input_pin,checks={})
    work[task]['checks'][checkpoint]=item
    return updated
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target');p.add_argument('state',type=Path);p.add_argument('task')
    p.add_argument('checkpoint');p.add_argument('pin');p.add_argument('record')
    p.add_argument('--na',help='A scoped exception needs a specific reason and a review record')
    p.add_argument('--catalog',type=Path);p.add_argument('--project',type=Path)
    a=p.parse_args();state=dot.read(a.state)
    plan=dot.plan(a.target,dot.read(a.catalog) if a.catalog else None,state,a.state.resolve().parent,project=dot.read(a.project) if a.project else None)
    print(json.dumps(advance(plan,state,a.task,a.checkpoint,a.pin,a.record,a.na),indent=2,ensure_ascii=False))
