/** Shared by the pull scripts: read the study table from Supabase with the keys in .env.local. */
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const base = process.env.SUPABASE_URL?.replace(/\/$/, '');
const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
const table = process.env.SUPABASE_TABLE || 'study_records';

/**
 * Every row matching `filter` (a PostgREST query string such as "kind=eq.survey"), oldest first.
 * PostgREST caps a response (1000 rows by default), so this pages through with Range.
 */
export async function fetchRows(filter = '') {
  if (!base || !key) {
    console.error('Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY (run with --env-file=.env.local).');
    process.exit(1);
  }
  const rows = [];
  const page = 500;
  for (let from = 0; ; from += page) {
    const res = await fetch(`${base}/rest/v1/${table}?select=*&order=received_at.asc${filter ? `&${filter}` : ''}`, {
      headers: { apikey: key, Authorization: `Bearer ${key}`, Range: `${from}-${from + page - 1}` },
    });
    if (!res.ok) throw new Error(`Supabase answered HTTP ${res.status}: ${await res.text()}`);
    const batch = await res.json();
    rows.push(...batch);
    if (batch.length < page) return rows;
  }
}

/** Writes data/<prefix>-<timestamp>.<ext> (data/ is gitignored: it holds participant answers). */
export function saveData(prefix, ext, content) {
  mkdirSync('data', { recursive: true });
  const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
  const file = join('data', `${prefix}-${stamp}.${ext}`);
  writeFileSync(file, content);
  return file;
}
