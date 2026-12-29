"""Convert the frozen production manifest into a one-time operator import."""
import collections
import json
from pathlib import Path
import re
import sys

def convert(root):
    index = json.loads((root/'index.json').read_text())
    rows = {}
    for lane, count in index['category_actual_counts'].items():
        if not re.fullmatch('[A-S]', lane):
            raise ValueError('Invalid category')
        group = json.loads((root/(lane+'.json')).read_text())
        if len(group) != count:
            raise ValueError('Count mismatch for '+lane)
        for item in group:
            key, owner, status = item['id'], item['assigned_agent'], item['current_status']
            if (key in rows or not key.startswith(lane+'-') or
                not re.fullmatch('[A-Za-z0-9_.-]+', key) or
                not re.fullmatch('0[1-6]', owner) or not re.fullmatch('[A-Z_]+', status)):
                raise ValueError('Invalid or duplicate record '+key)
            rows[key] = owner, status
    if len(rows) != index['baseline_total'] or collections.Counter(s for _,s in rows.values()) != index['baseline_status']:
        raise ValueError('Index is stale. Reconcile before import.')
    return rows

if __name__ == '__main__':
    rows = convert(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'work/map001/production/manifest')
    print('BEGIN;')
    print('LOCK TABLE control, tasks IN EXCLUSIVE MODE;')
    print("DO $$ BEGIN IF EXISTS (SELECT FROM tasks) OR NOT EXISTS (SELECT FROM control WHERE paused) THEN RAISE EXCEPTION 'Requires empty paused queue'; END IF; END $$;")
    print('COPY tasks(asset,lane,state) FROM STDIN;')
    for key, (lane,status) in sorted(rows.items()):
        print(key,lane,status,sep='\t')
    print(r'\.')
    print('COMMIT;')
    print('SELECT state,count(*) FROM tasks GROUP BY state ORDER BY state;')
