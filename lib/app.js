// API mantiqi: lokal app.py dagi endpointlar bilan bir xil shakl.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { batch, query } from './db.js';
import SEED from './seed.js';

const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS done(id TEXT PRIMARY KEY, done INTEGER NOT NULL DEFAULT 0, at TEXT)`,
  `CREATE TABLE IF NOT EXISTS day_notes(date TEXT PRIMARY KEY, body TEXT, updated TEXT)`,
  `CREATE TABLE IF NOT EXISTS day_dates(day TEXT PRIMARY KEY, done_on TEXT NOT NULL, updated TEXT)`,
  `CREATE TABLE IF NOT EXISTS notes(id TEXT PRIMARY KEY, cat TEXT, title TEXT, body TEXT, ord INTEGER DEFAULT 999, date TEXT)`,
  `CREATE TABLE IF NOT EXISTS words(id TEXT PRIMARY KEY, w TEXT NOT NULL, uz TEXT NOT NULL, ex TEXT, added TEXT, box INTEGER DEFAULT 1, due TEXT, seen TEXT)`,
  `CREATE TABLE IF NOT EXISTS mistakes(id TEXT PRIMARY KEY, wrong TEXT NOT NULL, "right" TEXT NOT NULL, why TEXT, date TEXT)`,
  `CREATE TABLE IF NOT EXISTS tests(id TEXT PRIMARY KEY, date TEXT, name TEXT, result TEXT, detail TEXT)`,
  `CREATE TABLE IF NOT EXISTS writings(id TEXT PRIMARY KEY, date TEXT, text TEXT, updated TEXT)`,
  `CREATE TABLE IF NOT EXISTS workbook(id TEXT PRIMARY KEY, book TEXT, unit INTEGER, kind TEXT, title TEXT, pos TEXT, uz TEXT, body TEXT, updated TEXT)`,
  `CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)`,
];

export const COLLECTIONS = {
  notes: ['id', 'cat', 'title', 'body', 'ord', 'date'],
  words: ['id', 'w', 'uz', 'ex', 'added', 'box', 'due', 'seen'],
  mistakes: ['id', 'wrong', 'right', 'why', 'date'],
  tests: ['id', 'date', 'name', 'result', 'detail'],
  writings: ['id', 'date', 'text', 'updated'],
  workbook: ['id', 'book', 'unit', 'kind', 'title', 'pos', 'uz', 'body', 'updated'],
};
const q = (c) => (c === 'right' ? '"right"' : c);
const now = () => new Date().toISOString().slice(0, 19);

// Kitob darslari data/seed.json da (lokal app.py ham shuni o'qiydi). Fayl o'zgargandagina bazaga yoziladi.
// Yangi yozuv qo'shiladi, tayyor yozuv yangilanadi; siz tahrirlagan yozuvga tegilmaydi.
async function syncWorkbook() {
  const rows = JSON.parse(readFileSync(new URL('../data/seed.json', import.meta.url), 'utf8')).workbook || [];
  const ver = createHash('sha1').update(rows.map((r) => `${r.id} ${r.updated}`).join('|')).digest('hex');
  const [have] = await query(`SELECT v FROM meta WHERE k='workbook_v'`);
  if (have?.v === ver) return;
  const cols = COLLECTIONS.workbook;
  const sql = `INSERT INTO workbook(${cols.join(',')}) VALUES(${cols.map(() => '?').join(',')})
    ON CONFLICT(id) DO UPDATE SET pos=excluded.pos, uz=excluded.uz, body=excluded.body, updated=excluded.updated
    WHERE workbook.updated<>excluded.updated AND (workbook.updated LIKE 'seed:%' OR workbook.updated LIKE '2026-12-01T00:__:__')`;
  // bitta so'rov juda katta bo'lib ketmasligi uchun 100 tadan
  for (let i = 0; i < rows.length; i += 100) await batch(rows.slice(i, i + 100).map((r) => [sql, cols.map((c) => r[c] ?? null)]));
  await query(`INSERT OR REPLACE INTO meta VALUES('workbook_v', ?)`, [ver]);
}

let ready = null;
export function ensureDb() {
  if (!ready) {
    ready = (async () => {
      await batch(SCHEMA.map((s) => [s]));
      const seeded = await query(`SELECT v FROM meta WHERE k='seeded'`);
      if (!seeded.length) {
        const stmts = [];
        for (const [name, rows] of Object.entries(SEED)) {
          const cols = COLLECTIONS[name];
          if (!cols) continue;
          for (const r of rows) stmts.push([`INSERT OR IGNORE INTO ${name}(${cols.map(q).join(',')}) VALUES(${cols.map(() => '?').join(',')})`, cols.map((c) => r[c] ?? null)]);
        }
        stmts.push([`INSERT OR REPLACE INTO meta VALUES('seeded', ?)`, [now()]]);
        await batch(stmts);
      }
      // darslar yuklanmasa ham sayt ishlayveradi; keyingi ishga tushishda qayta urinadi
      await syncWorkbook().catch((e) => console.error('workbook:', e));
    })().catch((e) => { ready = null; throw e; });
  }
  return ready;
}

export async function handle({ method, path, body }) {
  const parts = path.replace(/^\/+|\/+$/g, '').split('/');

  await ensureDb();
  const [name, id] = parts;

  if (method === 'GET') {
    if (name === 'state') {
      const [d, n, dd] = await batch([[`SELECT id FROM done WHERE done=1`], [`SELECT date, body FROM day_notes`], [`SELECT day, done_on FROM day_dates`]]);
      return [200, {
        done: Object.fromEntries(d.rows.map((r) => [r.id, 1])),
        dayNotes: Object.fromEntries(n.rows.map((r) => [r.date, r.body])),
        dates: Object.fromEntries(dd.rows.map((r) => [r.day, r.done_on])),
      }];
    }
    if (COLLECTIONS[name]) return [200, await query(`SELECT ${COLLECTIONS[name].map(q).join(',')} FROM ${name}`)];
    if (name === 'export') {
      const names = [...Object.keys(COLLECTIONS), 'done', 'day_notes', 'day_dates'];
      const res = await batch(names.map((n) => [`SELECT * FROM ${n}`]));
      return [200, Object.fromEntries(names.map((n, i) => [n, res[i].rows]))];
    }
    if (name === 'version') return [200, { version: 4, db: 'turso' }];
  }

  if (method === 'POST') {
    if (name === 'done') {
      const on = body?.done ? 1 : 0;
      await query(`INSERT INTO done VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET done=excluded.done, at=excluded.at`, [String(body?.id), on, on ? now() : null]);
      return [200, { ok: true }];
    }
    if (name === 'daynote') {
      const text = String(body?.body || '');
      if (text.trim()) await query(`INSERT INTO day_notes VALUES(?,?,?) ON CONFLICT(date) DO UPDATE SET body=excluded.body, updated=excluded.updated`, [String(body?.date), text, now()]);
      else await query(`DELETE FROM day_notes WHERE date=?`, [String(body?.date)]);
      return [200, { ok: true }];
    }
    if (name === 'daydate') {
      const on = String(body?.on || '');
      if (on && !/^\d{4}-\d{2}-\d{2}$/.test(on)) return [400, { error: 'bad date' }];
      if (on) await query(`INSERT INTO day_dates VALUES(?,?,?) ON CONFLICT(day) DO UPDATE SET done_on=excluded.done_on, updated=excluded.updated`, [String(body?.key), on, now()]);
      else await query(`DELETE FROM day_dates WHERE day=?`, [String(body?.key)]);
      return [200, { ok: true }];
    }
    if (COLLECTIONS[name]) {
      if (!body?.id) return [400, { error: 'id required' }];
      const cols = COLLECTIONS[name];
      await query(`INSERT OR REPLACE INTO ${name}(${cols.map(q).join(',')}) VALUES(${cols.map(() => '?').join(',')})`, cols.map((c) => body[c] ?? null));
      return [200, { ok: true }];
    }
  }

  if (method === 'DELETE' && COLLECTIONS[name] && name !== 'workbook' && id) {
    await query(`DELETE FROM ${name} WHERE id=?`, [decodeURIComponent(id)]);
    return [200, { ok: true }];
  }
  return [404, { error: 'not found' }];
}
