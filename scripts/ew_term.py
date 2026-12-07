"""Yangi formula atamalarini ikkala index.html ga qo'shadi: python scripts/ew_term.py terms.json  ({"TERMS": {}, "WORDS": {"o'zbekcha": "english"}})"""
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
new = json.load(open(sys.argv[1], encoding='utf-8'))
for p in ('public/index.html', 'static/index.html'):
    s = open(f'{R}/{p}', 'rb').read().decode('utf-8')
    for name in ('TERMS', 'WORDS'):
        m = re.search(r'const ' + name + r'=(\{.*?\});', s)
        d = json.loads(m.group(1)); d.update(new.get(name, {}))
        s = s[:m.start(1)] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
    open(f'{R}/{p}', 'wb').write(s.encode('utf-8'))
print('qoshildi:', {k: list(v) for k, v in new.items()})
