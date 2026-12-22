import json,re,sys
from pathlib import Path
P=Path(__file__).parent
a=json.load(open(P/'records/bounds.json'));b=json.load(open(P.parent/'Forecourt/records/full/candidate.json'))['records']
seen=set()
for n,(t,c,(lo,hi),m,f,v) in a.items():
 if n not in b:continue
 fam=b[n]['family'];key=(re.sub(r'\.\d+$','',n),fam)
 if not re.search(sys.argv[1],fam) or (len(sys.argv)>2 and not re.search(sys.argv[2],n)):continue
 if len(sys.argv)<4 and key in seen:continue
 seen.add(key);print(n,','.join(str(round(k)) for k in lo),','.join(str(round(k)) for k in hi),' '.join(m).replace('Foundry / stock','@'+b[n]['sheet']),f)
