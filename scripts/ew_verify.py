"""Yangi darslarni baza nusxasida brauzerda sinaydi; --live: haqiqiy bazani yangilaydi."""
import html, json, os, random, re, shutil, sqlite3, subprocess, sys, tempfile, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(tempfile.gettempdir(), 'ew-work')  # matn, meta, zaxira va sinov nusxalari
os.makedirs(S, exist_ok=True)
DB = R + r'\data\english.db'
UNITS = [int(a) for a in sys.argv[1:] if a.isdigit()]
BOOK = sys.argv[1]
tag = BOOK + '-' + '-'.join(map(str, UNITS))

def snapshot(path):
    c = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    q = lambda s: c.execute(s).fetchall()
    other = (q('select id from tasks where done=1 order by id'), q('select * from day_dates order by day'), q('select * from notes order by id'),
             q('select * from day_notes order by date'), q('select * from words order by id'), q('select * from mistakes order by id'),
             q('select * from tests order by id'), q('select * from writings order by id'))
    wb = {r[0]: r[1:] for r in q('select id,unit,title,body,updated from workbook')}
    c.close(); return other, wb

if '--live' in sys.argv:
    back = f'{DB}-before-units-{tag}'
    k = 2
    while os.path.exists(back):
        back = f'{DB}-before-units-{tag}-{k}'; k += 1
    a = sqlite3.connect(DB); b = sqlite3.connect(back); a.backup(b); b.close(); a.close()
    before = snapshot(DB); sys.path.insert(0, R)
    import app
    app.init_db()
    after = snapshot(DB)
    changed = [k for k in after[1] if after[1][k] != before[1].get(k)]
    print('haqiqiy baza: ozgargan soz', len(changed), '| faqat shu unitlar', {int(after[1][k][0]) for k in changed} == set(UNITS),
          '| jami', len(after[1]), "| boshqa ma'lumot ozgarmadi", before[0] == after[0])
    try:
        wb = json.load(urllib.request.urlopen('http://127.0.0.1:8765/api/workbook', timeout=5))
        print('ishlab turgan server: dars korinishidagi soz', sum(x['body'].startswith('## ') for x in wb))
    except Exception as e:
        print('server:', type(e).__name__)
    sys.exit()

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 8932; base = f'http://127.0.0.1:{PORT}'
L = S + '/lc28'
shutil.rmtree(L, ignore_errors=True); os.makedirs(L + '/data')
shutil.copy(R + '/app.py', L); shutil.copytree(R + '/static', L + '/static'); shutil.copytree(R + '/public', L + '/public'); shutil.copy(R + '/data/seed.json', L + '/data/')
a = sqlite3.connect(f'file:{DB}?mode=ro', uri=True); c = sqlite3.connect(L + '/data/english.db'); a.backup(c); a.close(); c.close()
srv = subprocess.Popen([sys.executable, '-B', 'app.py', '--no-browser'], cwd=L, env=dict(os.environ, PORT=str(PORT)), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(40):
        try:
            urllib.request.urlopen(base + '/', timeout=2); break
        except Exception:
            time.sleep(0.5)
    js = r"""(async()=>{const out=[];const ok=(n,c)=>out.push((c?'PASS ':'FAIL ')+n);const W=(m=250)=>new Promise(r=>setTimeout(r,m));const q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)];
const vis=()=>qa('main>section:not(.hide)')[0],h1=()=>vis().querySelector('h1').textContent,go=async h=>{location.hash=h;await W()};
try{for(let i=0;i<60&&!q('#nav a');i++)await W(100);await W(1500);
for(const u of UNITS){await go('kitob-BOOK/'+u);const names=qa('a.wlink b').map(x=>x.textContent);ok('unit '+u+': 20 soz',names.length===20);
 for(const w of names){await go('kitob-BOOK/'+u+'/'+w);const v=vis(),txt=v.textContent;const why=[];
  if(h1()!==w)why.push('sarlavha');
  if(v.querySelectorAll('.ls').length<5)why.push('bolim');
  if(v.querySelectorAll('.formula').length<2)why.push('formula');
  if(v.querySelectorAll('.lt').length<2)why.push('jadval');
  if(v.querySelectorAll('.fixes li').length<2)why.push('xato kartasi');
  if(v.querySelectorAll('.quiz details').length<2)why.push('savol');
  const bad=txt.match(/\*\*|\| |## |❌|(^|\n)[=?>] /);if(bad)why.push('xom belgi '+txt.slice(Math.max(0,bad.index-30),bad.index+30));
  if([...v.querySelectorAll('.slot,.tok')].some(e=>/[\[\]]/.test(e.textContent)||!e.textContent.trim()))why.push('formula boshligi');
  if(v.querySelectorAll('.toc-w button').length!==v.querySelectorAll('.ls').length)why.push('panel');
  if(document.documentElement.scrollWidth>innerWidth)why.push('yon skroll '+document.documentElement.scrollWidth);
  const over=[...v.querySelectorAll('.ls *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>innerWidth+1&&!e.closest('.ltw')});if(over.length)why.push('toshgan '+over[0].className);
  const wide=innerWidth>900?qa('.ltw').filter(e=>e.scrollWidth>e.clientWidth+1).length:0;if(wide)why.push('keng jadval '+wide);
  ok(u+' '+w+(why.length?': '+why.join(', '):''),!why.length)}}
await go('kitob-ew1/1/agree');ok('1-unit joyida',qa('.ls').length>5);
await go('kitob-ew1/30/above');ok('30-unit darsi ochiladi',!!q('.lesson-w')&&vis().querySelector('h1').textContent==='above');
}catch(e){ok('XATO '+e.message,false)}const p=document.createElement('pre');p.id='T';p.textContent=out.join('\n');document.body.appendChild(p)})();""".replace('UNITS', json.dumps(UNITS)).replace('BOOK', BOOK)
    page = L + '/static/index.html'
    s = open(page, encoding='utf-8').read()
    open(page, 'w', encoding='utf-8').write(s.replace('</body>', f'<script>{js}</script>\n</body>'))

    def chrome(*args, budget=90000):
        return subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--force-prefers-reduced-motion', f'--user-data-dir={S}/pl{random.randrange(10**8)}', '--enable-logging=stderr', f'--virtual-time-budget={budget}', *args], capture_output=True, timeout=240)
    for name, w, h in [('kompyuter', 1280, 850), ('telefon', 390, 800)]:
        open(L + f'/static/{name}.html', 'w', encoding='utf-8').write(f'<!doctype html><body style="margin:0"><iframe src="/" style="width:{w}px;height:{h}px;border:0"></iframe><script>const f=document.querySelector("iframe");const t=setInterval(()=>{{const p=f.contentDocument&&f.contentDocument.getElementById("T");if(p){{clearInterval(t);const q=document.createElement("pre");q.id="T";q.textContent=p.textContent;document.body.appendChild(q)}}}},500)</script>')
        r = chrome(f'--window-size={max(w + 40, 600)},{h + 60}', '--dump-dom', f'{base}/{name}.html')
        m = re.search(r'<pre id="T">(.*?)</pre>', r.stdout.decode('utf-8', 'replace'), re.S)
        res = html.unescape(m.group(1)) if m else 'NATIJA YOQ'
        err = [l for l in r.stderr.decode('utf-8', 'replace').splitlines() if 'CONSOLE' in l]
        print(f'{name}: PASS', res.count('PASS '), 'FAIL', res.count('FAIL '), '| konsol', len(err), err[:2])
        print('\n'.join(l for l in res.split('\n') if not l.startswith('PASS')))
    open(page, 'w', encoding='utf-8').write(s)
finally:
    srv.kill(); srv.wait()
shutil.rmtree(L, ignore_errors=True)
