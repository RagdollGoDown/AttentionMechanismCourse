#!/usr/bin/env node
/**
 * Pull the reflection survey from Supabase: answers grouped by question (ready for thematic coding),
 * plus a CSV with one row per session.
 *
 *   npm run survey                 # study sessions only
 *   npm run survey -- --debug      # include ?debug sessions
 *   npm run survey -- --no-save    # print only, no CSV
 *
 * Writes data/survey-<timestamp>.csv (gitignored: it holds participant answers).
 */
import { fetchRows, saveData } from './supabase.mjs';

/** Same ids and order as SURVEY.open in content/tests.ts (that file can't be imported from plain Node). */
const QUESTIONS = {
  helped: 'Think of a moment when something clicked. What was it?',
  stuck: 'Was there a moment you got stuck? What did you do then?',
  revise: 'After writing an explanation, you could change it. Did you? What made you decide?',
  byte: 'How did it feel to have Byte with you during the lesson? Did he make you want to keep going, get in the way, or neither?',
};

const args = new Set(process.argv.slice(2));
const includeDebug = args.has('--debug');
const save = !args.has('--no-save');

const rows = (await fetchRows('kind=eq.survey')).filter((r) => includeDebug || !r.debug);

// One survey per session: if a session sent it twice, keep the last one.
const bySession = new Map();
for (const r of rows) bySession.set(r.session_id, r);
const surveys = [...bySession.values()].map((r) => ({
  session: r.session_id,
  condition: r.condition ?? '—',
  debug: r.debug,
  receivedAt: r.received_at,
  durationS: r.data?.durationMs != null ? Math.round(r.data.durationMs / 1000) : null,
  open: r.data?.open ?? {},
}));

// Every question id seen, known ones first in survey order.
const ids = [...new Set([...Object.keys(QUESTIONS), ...surveys.flatMap((s) => Object.keys(s.open))])];

const counts = surveys.reduce((a, s) => ({ ...a, [s.condition]: (a[s.condition] ?? 0) + 1 }), {});
console.log(`Surveys: ${surveys.length} (${Object.entries(counts).map(([c, n]) => `${c} ${n}`).join(', ') || 'none'})${includeDebug ? ', debug included' : ''}`);

for (const id of ids) {
  console.log(`\n━━ ${id}: ${QUESTIONS[id] ?? '(question not in the script)'}`);
  for (const cond of ['ai', 'control', '—']) {
    const answers = surveys.filter((s) => s.condition === cond && (s.open[id] ?? '').trim());
    if (!answers.length) continue;
    console.log(`\n  [${cond}]`);
    for (const s of answers) console.log(`  • ${s.session.slice(0, 8)}: ${s.open[id].trim().replace(/\s*\n\s*/g, ' / ')}`);
  }
  const blank = surveys.filter((s) => !(s.open[id] ?? '').trim()).length;
  if (blank) console.log(`\n  (${blank} left blank)`);
}

if (save && surveys.length) {
  const cell = (v) => {
    const t = v == null ? '' : String(v);
    return /[",\n\r]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
  };
  const header = ['session_id', 'condition', 'debug', 'received_at', 'duration_s', ...ids];
  const lines = surveys.map((s) => [s.session, s.condition, s.debug, s.receivedAt, s.durationS, ...ids.map((id) => s.open[id])].map(cell).join(','));
  const file = saveData('survey', 'csv', [header.join(','), ...lines].join('\n') + '\n');
  console.log(`\nSaved ${surveys.length} surveys to ${file}`);
}
