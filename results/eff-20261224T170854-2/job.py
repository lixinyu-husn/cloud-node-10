import json,datetime
rows=[{'i':i,'sq':i*i} for i in range(20000)]
out={'n':len(rows),'sum':sum(r['sq'] for r in rows),'at':datetime.datetime.utcnow().isoformat()}
open('RESULT.json','w').write(json.dumps(out))
print(json.dumps(out))
