// Carica nella Consolle (Drive privato + foglio Documenti) i manuali PDF nuovi, le dichiarazioni CE di famiglia rev2 (IT/EN/FR/ES) e i Word di origine.
// Tutto con spia AZZURRA ("nuovo, da rivedere e approvare"): l'utente apre ogni documento e preme ✔ → verde.
// Uso: node --env-file=.env scripts/carica-consolle-rev.mjs <URL_API> [--dry]
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, basename } from 'node:path';
const API = process.argv[2], DRY = process.argv.includes('--dry'), { INIT_EMAIL, INIT_PASSWORD } = process.env;
const DESK = join(homedir(), 'Desktop');
const WORD = join(homedir(), 'Dropbox/BACKUP DOC GETTONIERE (doc.gettoniere.shop)/WORD ORIGINE MANUALI (18-11-2026)');
const post = async (path, body, token, method = 'POST', query = {}) => {
  const init = { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, redirect: 'manual', body: JSON.stringify({ path, method, query, body, token }) };
  let r = await fetch(API, init); if (r.status >= 300 && r.status < 400) r = await fetch(r.headers.get('location'));
  const t = await r.text(); let j; try { j = JSON.parse(t); } catch { throw new Error(path + ': risposta non valida: ' + t.slice(0, 120)); }
  if (j.error) throw new Error(path + ': ' + j.error); return j.data;
};
const rd = f => JSON.parse(readFileSync(new URL('../data/' + f, import.meta.url), 'utf8'));
const prod = Object.fromEntries(rd('prodotti.json').map(p => [p.sku, p]));
const pulito = s => String(s).replace(/[\\/:*?"<>|]+/g, '').replace(/\s+/g, ' ').trim().slice(0, 60);
const oggi = new Date().toISOString().slice(0, 10);
const descr = sku => pulito(prod[sku]?.desc || prod[sku]?.name || (sku === 'SC802165' ? 'Gettoniera per 3 gruppi lampade' : sku));

// 1) manuali: l'ultima revisione per (codice, lingua) tra le cartelle MANUALI_rev3..6
const man = {};
for (const d of ['MANUALI_rev3', 'MANUALI_rev4', 'MANUALI_rev5', 'MANUALI_rev6', 'MANUALI_rev10']) {
  const dir = join(DESK, d, 'IMPORT'); if (!existsSync(dir)) continue;
  for (const f of readdirSync(dir)) {
    const m = f.match(/^(.+?)_manuale_(\w\w)_rev(\d+)_/); if (!m) continue;
    const k = m[1] + '|' + m[2].toUpperCase(); if (!man[k] || +m[3] > man[k].rev) man[k] = { sku: m[1], lang: m[2].toUpperCase(), rev: +m[3], path: join(dir, f) };
  }
}
// 2) dichiarazioni CE rev2 (non BOZZA) → chiave LINGUA-FAMIGLIA su tutti i codici della famiglia
const famMap = rd('ce-famiglie-codici.json').famiglie;
if (!famMap.F3L.some(p => p.sku === 'SC802165')) famMap.F3L.push({ sku: 'SC802165', nome: 'Gettoniera per il comando di 3 Gruppi Lampade indipendenti sino a 3500W / cada' });
const ceDir = join(DESK, 'DICHIARAZIONI_CE_rev2'), ce = [];
for (const f of readdirSync(ceDir)) {
  const m = f.match(/^DOC_CE_(F\w+?)_.*_rev2(?:_(EN|FR|ES))?\.pdf$/); if (!m || f.includes('BOZZA')) continue;
  ce.push({ fam: m[1], lang: m[2] || 'IT', path: join(ceDir, f) });
}
// 3) Word di origine
const wordRows = readFileSync(join(WORD, 'INDICE.csv'), 'utf8').trim().split('\n').slice(1).map(l => l.split(';')).map(([sku, lang, file]) => ({ sku, lang, path: join(WORD, file) }));
console.log(`manuali: ${Object.keys(man).length}; DoC: ${ce.length} file su ${new Set(ce.map(c => c.fam)).size} famiglie; Word: ${wordRows.length}`);
if (DRY) process.exit(0);

const { token } = await post('login', { email: INIT_EMAIL, password: INIT_PASSWORD });
const ex = Object.fromEntries((await post('documenti', undefined, token, 'GET')).map(d => [d.sku + '|' + d.tipo, d]));
// SC311139 è il gettone Shoppy: il manuale che aveva era della gettoniera (ora SC802165) → tolgo i documenti sbagliati
for (const t of ['istruzioni', 'ce']) if (ex['SC311139|' + t]) { await post('documenti', undefined, token, 'DELETE', { sku: 'SC311139', tipo: t }); console.log('rimosso documento errato SC311139', t); }
const lingueDi = (sku, tipo) => { try { return JSON.parse(ex[sku + '|' + tipo]?.lingue || '{}'); } catch { return {}; } };
const upload = async (nome, path) => { const up = await post('documento-carica', { nome, base64: readFileSync(path).toString('base64') }, token); return { origine: basename(path), data: oggi, ext: nome.split('.').pop(), file_id: up.id, nome: up.nome }; };
const cache = new Map(), up1 = async (nome, path) => { if (!cache.has(path)) cache.set(path, await upload(nome, path)); return cache.get(path); };
const err = [];
const salva = async (sku, tipo, lingue, origine) => { await post('documenti', [{ sku, tipo, stato: 'azzurro', lingue, origine }], token); };

// prodotto nuovo SC802165 (codice del sito) se manca nel catalogo della Consolle
const pr = await post('prodotti', undefined, token, 'GET');
if (!pr.some(p => p.sku === 'SC802165')) {
  await post('prodotti', [{ sku: 'SC802165', nome: 'Gettoniera per il comando di 3 Gruppi Lampade indipendenti sino a 3500W / cada', descrizione: 'Gettoniera a monete per 3 Impianti luce', prezzo: 915, categoria: 'Gettoniere Per Luci', foto_url: 'https://files.scontrino.com/files/3072545/list-Gettoniera_3_impianti_luce_display_LED.jpg?1792418801' }], token);
  console.log('aggiunto prodotto SC802165 (prezzo 915 = 750 + IVA, da verificare)');
}

// manuali + Word → riga "istruzioni"
const perSku = {};
for (const m of Object.values(man)) (perSku[m.sku] ||= { man: [], word: [] }).man.push(m);
for (const w of wordRows) if (perSku[w.sku]) perSku[w.sku].word.push(w);
let n = 0;
for (const [sku, x] of Object.entries(perSku)) {
  try {
    const lingue = lingueDi(sku, 'istruzioni');
    for (const k of Object.keys(lingue)) if (k.endsWith('-WORD')) delete lingue[k];
    for (const m of x.man) lingue[m.lang] = { ...(await up1(`${sku}_${descr(sku)}_${m.lang}.pdf`, m.path)), origine: 'manuale rev' + m.rev + ' nel modello master' };
    for (const w of x.word) lingue[w.lang + '-WORD'] = { ...(await up1(`${sku}_${descr(sku)}_${w.lang}_origine.docx`, w.path)), origine: 'Word di origine' };
    await salva(sku, 'istruzioni', lingue, ex[sku + '|istruzioni']?.origine || 'modello master'); n++; process.stdout.write('.');
  } catch (e) { err.push(sku + ': ' + e.message); process.stdout.write('x'); }
}
console.log('\nistruzioni aggiornate:', n);

// dichiarazioni CE → riga "ce": solo le chiavi di famiglia nuove (le vecchie LINGUA-Fx e i vecchi manuali usati come CE vengono sostituiti)
const cePer = {}; let nce = 0;
for (const c of ce) {
  const up = await up1(basename(c.path), c.path);
  for (const p of famMap[c.fam]) (cePer[p.sku] ||= {})[c.lang + '-' + c.fam] = { ...up, origine: 'DoC di famiglia rev2 18/11/2026' };
}
for (const [sku, lingue] of Object.entries(cePer)) {
  try { await salva(sku, 'ce', lingue, 'DoC di famiglia rev2 18/11/2026'); nce++; process.stdout.write('.'); } catch (e) { err.push(sku + ' ce: ' + e.message); process.stdout.write('x'); }
}
console.log('\nschede CE aggiornate:', nce);
if (err.length) console.log('ERRORI:\n' + err.join('\n'));
