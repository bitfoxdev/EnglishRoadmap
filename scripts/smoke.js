// API'ni tez tekshirish: node scripts/smoke.js  (lokal SQLite bilan)
import assert from 'node:assert';
const { handle } = await import('../lib/app.js');
const call = (method, path, body) => handle({ method, path, body });

let s, d;
[s, d] = await call('GET', 'notes');             assert.equal(s, 200); assert.ok(d.length >= 12, 'seed notes');
[s] = await call('POST', 'done', { id: '2026-11-30-0', done: true }); assert.equal(s, 200);
[s] = await call('POST', 'daydate', { key: '2026-11-30', on: '2026-12-01' }); assert.equal(s, 200);
[s] = await call('POST', 'daydate', { key: '2026-11-30', on: 'bad' }); assert.equal(s, 400);
[s] = await call('POST', 'daynote', { date: '2026-11-30', body: 'Unit 1 — 90%' }); assert.equal(s, 200);
[s, d] = await call('GET', 'state');
assert.equal(d.done['2026-11-30-0'], 1); assert.equal(d.dates['2026-11-30'], '2026-12-01'); assert.equal(d.dayNotes['2026-11-30'], 'Unit 1 — 90%');
[s] = await call('POST', 'done', { id: '2026-11-30-0', done: false });
[s, d] = await call('GET', 'state');             assert.equal(d.done['2026-11-30-0'], undefined);
[s] = await call('POST', 'words', { id: 'wt', w: 'test', uz: 'sinov', box: 2, due: '2026-12-05' }); assert.equal(s, 200);
[s, d] = await call('GET', 'words');             assert.equal(d.find((x) => x.id === 'wt').box, 2);
[s] = await call('DELETE', 'words/wt');           assert.equal(s, 200);
[s] = await call('POST', 'writings', { id: '2026-11-30-3', date: '2026-11-30', text: 'Hi.' }); assert.equal(s, 200);
[s, d] = await call('GET', 'export');            assert.ok(d.writings.length === 1 && d.day_dates.length === 1);
[s, d] = await call('GET', 'workbook');          assert.equal(s, 200); assert.ok(d.filter((x) => x.book === 'ew1').length === 600 && d.filter((x) => x.book === 'ew2').length === 600, 'EW darslari');
console.log('smoke ok');
