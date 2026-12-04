#!/usr/bin/env node
/**
 * Pull every study record from Supabase, save it locally, print an overview.
 *
 *   npm run pull                 # study records only (debug sessions left out of the summary)
 *   npm run pull -- --debug      # include ?debug sessions in the summary
 *   npm run pull -- --no-save    # summary only, no file written
 *
 * Reads SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, SUPABASE_TABLE from .env.local.
 * Writes data/records-<timestamp>.json (gitignored: it holds participant answers).
 */
import { fetchRows, saveData } from './supabase.mjs';

const args = new Set(process.argv.slice(2));
const includeDebug = args.has('--debug');
const save = !args.has('--no-save');

const rows = await fetchRows();

if (save) {
  const file = saveData('records', 'json', JSON.stringify(rows, null, 2));
  console.log(`Saved ${rows.length} rows to ${file}\n`);
}

const kept = includeDebug ? rows : rows.filter((r) => !r.debug);
const debugCount = rows.length - rows.filter((r) => !r.debug).length;

// ---- Totals ----------------------------------------------------------------
console.log(`Rows: ${rows.length} (${debugCount} debug${includeDebug ? ', included' : ', left out below'})`);
const byKind = {};
for (const r of kept) {
  const c = r.condition ?? '—';
  byKind[r.kind] ??= {};
  byKind[r.kind][c] = (byKind[r.kind][c] ?? 0) + 1;
}
console.table(byKind);

// ---- One line per session ---------------------------------------------------
// The pre-test is sent before the condition is drawn, so take the condition from any record of the session.
const sessions = new Map();
for (const r of kept) {
  const s = sessions.get(r.session_id) ?? { participant: r.participant_id ?? '', condition: null, first: r.received_at, records: [] };
  s.condition ??= r.condition;
  if (r.participant_id) s.participant = r.participant_id;
  s.records.push(r);
  sessions.set(r.session_id, s);
}

const pct = (score, max) => (max ? `${Math.round((100 * score) / max)}%` : '');
function testCell(s, which) {
  const t = s.records.filter((r) => r.kind === 'test' && r.data?.test === which).at(-1);
  if (!t) return '';
  // LG2 (the compute items) was dropped on Dec 1, 2026: leave it out so runs before and after score the same items.
  const goals = Object.entries(t.data.byGoal ?? {}).filter(([g]) => g !== 'LG2').map(([, v]) => v);
  const score = goals.reduce((a, g) => a + g.score, 0);
  const max = goals.reduce((a, g) => a + g.max, 0);
  const pending = goals.reduce((a, g) => a + g.pending, 0);
  return `${score}/${max} ${pct(score, max)}${pending ? ` (+${pending} by hand)` : ''}`;
}
function minutes(s) {
  const log = s.records.filter((r) => r.kind === 'session').at(-1)?.data;
  const ev = log?.events;
  if (!Array.isArray(ev) || ev.length < 2) return '';
  const t = (e) => e.t ?? e.ts ?? e.time;
  const a = t(ev[0]);
  const b = t(ev.at(-1));
  if (typeof a !== 'number' || typeof b !== 'number') return '';
  return Math.round((b - a) / 60000);
}

// The profile answers (age range, studies, how they heard of the study). Question ids: PROFILE in content/steps.ts.
const PROFILE_IDS = ['age', 'education', 'source'];
const profile = (s) => s.records.filter((r) => r.kind === 'profile').at(-1)?.data ?? null;

const table2 = [...sessions.entries()].map(([id, s]) => ({
  session: id.slice(0, 8),
  participant: s.participant,
  condition: s.condition ?? '—',
  started: s.first?.slice(0, 16).replace('T', ' '),
  age: profile(s)?.answers?.age ?? '',
  pre: testCell(s, 'pre'),
  post: testCell(s, 'post'),
  survey: s.records.some((r) => r.kind === 'survey') ? 'yes' : '',
  log: s.records.some((r) => r.kind === 'session') ? 'yes' : '',
  min: minutes(s),
}));
console.log(`\nSessions: ${sessions.size}`);
console.table(table2);

// ---- Pre/post per condition (complete sessions only, auto-scored points) ------
const complete = table2.filter((r) => r.pre && r.post);
if (complete.length) {
  const frac = (cell) => {
    const m = cell.match(/^(\d+(?:\.\d+)?)\/(\d+(?:\.\d+)?)/);
    return m && Number(m[2]) ? Number(m[1]) / Number(m[2]) : null;
  };
  const agg = {};
  for (const r of complete) {
    const a = (agg[r.condition] ??= { n: 0, pre: 0, post: 0 });
    a.n += 1;
    a.pre += frac(r.pre) ?? 0;
    a.post += frac(r.post) ?? 0;
  }
  const out = {};
  for (const [c, a] of Object.entries(agg)) {
    out[c] = { n: a.n, 'mean pre': pct(a.pre, a.n), 'mean post': pct(a.post, a.n), gain: `${Math.round((100 * (a.post - a.pre)) / a.n)} pts` };
  }
  console.log('\nPre → post (auto-scored items only, open answers not counted):');
  console.table(out);
}

// ---- Who took part (one count per session with a profile) -----------------------
const profiled = [...sessions.values()].filter((s) => profile(s));
if (profiled.length) {
  console.log(`\nWho took part (${profiled.length} sessions with a profile; "other" texts in the saved JSON):`);
  for (const q of PROFILE_IDS) {
    const counts = {};
    for (const s of profiled) {
      const answer = profile(s).answers?.[q] ?? '(none)';
      const c = s.condition ?? '—';
      counts[answer] ??= {};
      counts[answer][c] = (counts[answer][c] ?? 0) + 1;
    }
    console.log(`\n${q}:`);
    console.table(counts);
  }
}
