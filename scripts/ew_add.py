"""Yangi kitob unitlari: tekshiruv -> seed.json + IPA -> loyiha tekshiruvi -> brauzer sinovi -> haqiqiy baza.

python scripts/ew_add.py ew2 9 10
Kirish fayllari vaqtinchalik papkada (%TEMP%/ew-work): md_ew2_9.txt ("@@ so'z" bloklari) va meta_ew2_9.json {"so'z": [turkum, tarjima, Britaniya, Amerika]}.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
sys.stdout.reconfigure(encoding='utf-8')
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(tempfile.gettempdir(), 'ew-work')  # matn, meta, zaxira va sinov nusxalari
os.makedirs(S, exist_ok=True)
BOOK, UNITS = sys.argv[1], [int(a) for a in sys.argv[2:]]
EW = R + r'\scripts\ew.py'

def run(*cmd):
    r = subprocess.run([sys.executable, '-B', *cmd], capture_output=True, cwd=S, env=dict(os.environ, PYTHONIOENCODING='utf-8'), timeout=580)
    return r.returncode, r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')

rows, ipa_new = [], {}
for u in UNITS:
    rc, out = run(EW, 'draft', BOOK, str(u), f'{S}/md_{BOOK}_{u}.txt')
    print(out.strip())
    if rc: sys.exit(1)
    meta = json.load(open(f'{S}/meta_{BOOK}_{u}.json', encoding='utf-8'))
    blocks = re.split(r'^@@ ', open(f'{S}/md_{BOOK}_{u}.txt', encoding='utf-8').read(), flags=re.M)[1:]
    assert [b.split('\n')[0].strip() for b in blocks] == list(meta), ('meta tartibi', u)
    for i, block in enumerate(blocks, 1):
        word, _, body = block.partition('\n')
        word = word.strip()
        pos, uz, uk, us = meta[word]
        rows.append({'id': f'{BOOK}-{u}-{i}', 'book': BOOK, 'unit': u, 'kind': 'word', 'title': word, 'pos': pos, 'uz': uz, 'body': body.strip(), 'updated': 'seed:1'})
        ipa_new[word.lower()] = [['', uk, us]]

stamp = time.strftime('%H%M%S')
back = f'{S}/before-{BOOK}-{"-".join(map(str, UNITS))}-{stamp}'
os.makedirs(back)

def keep(path):
    shutil.copy(f'{R}/{path}', f'{back}/{path.replace("/", "_")}')

# seed.json
keep('data/seed.json')
raw = open(R + '/data/seed.json', 'rb').read()
seed = json.loads(raw.decode('utf-8'))
have = {r['id']: r for r in seed['workbook']}
added = changed = 0
for new in rows:
    old = have.get(new['id'])
    if not old:
        seed['workbook'].append(new); added += 1
    elif any(old[k] != new[k] for k in ('title', 'pos', 'uz', 'body')):
        n = int(str(old['updated']).split(':')[1]) + 1
        old.update(new, updated=f'seed:{n}'); changed += 1
text = json.dumps(seed, ensure_ascii=False, indent=1) + '\n'
open(R + '/data/seed.json', 'wb').write((text.replace('\n', '\r\n') if b'\r\n' in raw else text).encode('utf-8'))
print(f'seed.json: yangi {added}, ozgargan {changed}')

# IPA (ikkala index.html; mavjud transkripsiyaga tegilmaydi)
for path in ('public/index.html', 'static/index.html'):
    keep(path)
    html = open(f'{R}/{path}', 'rb').read().decode('utf-8')
    found = re.search(r'const IPA=(\{.*?\});', html)
    ipa = json.loads(found.group(1))
    assert json.dumps(ipa, ensure_ascii=False, separators=(',', ':')) == found.group(1), 'IPA formati boshqacha'
    keys = [k for k in ipa_new if k not in ipa]
    for k in keys:
        ipa[k] = ipa_new[k]
    ipa = dict(sorted(ipa.items()))
    html = html[:found.start(1)] + json.dumps(ipa, ensure_ascii=False, separators=(',', ':')) + html[found.end(1):]
    open(f'{R}/{path}', 'wb').write(html.encode('utf-8'))
    print(path, 'IPA +', len(keys), '| avvaldan bor:', [k for k in ipa_new if k not in keys])

rc, out = run(EW, 'check', BOOK, ','.join(map(str, UNITS)))
print('\n'.join(l for l in out.splitlines() if 'XATO' in l or l.startswith((BOOK, 'Natija'))))
if rc: sys.exit(1)
rc, out = run(R + '/scripts/ew_verify.py', BOOK, *map(str, UNITS))
summary = [l for l in out.splitlines() if re.match(r'(kompyuter|telefon):|FAIL', l)]
print('\n'.join(summary))
if rc or len([l for l in summary if re.match(r'(kompyuter|telefon): PASS \d+ FAIL 0 \| konsol 0', l)]) != 2:
    print(out[-3000:]); print("BRAUZER SINOVI O'TMADI: haqiqiy bazaga yozilmadi"); sys.exit(1)
rc, out = run(R + '/scripts/ew_verify.py', BOOK, *map(str, UNITS), '--live')
print(out.strip())
sys.exit(rc)
