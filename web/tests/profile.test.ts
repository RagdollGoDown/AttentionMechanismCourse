import { afterEach, describe, expect, it, vi } from 'vitest';
import { CONSENT, PROFILE } from '@/content/steps';
import { RecordSchema } from '@/lib/collect/schema';
import { sendProfile } from '@/lib/collect/send';
import { createLogger } from '@/lib/log';

afterEach(() => vi.unstubAllGlobals());

describe('profile questions', () => {
  it('asks age, education and source, each with unique options and a way to opt out', () => {
    expect(PROFILE.questions.map((q) => q.id)).toEqual(['age', 'education', 'source']);
    for (const q of PROFILE.questions) {
      expect(new Set(q.options).size).toBe(q.options.length);
      expect(q.options).toContain('Prefer not to say');
    }
  });

  it('is named on the consent page, since it is stored', () => {
    const consent = CONSENT.collected.join(' ');
    for (const word of ['age', 'study', 'heard']) expect(consent).toContain(word);
  });

  it('is accepted by /api/records, sent alone, and only with consent', async () => {
    const fetchMock = vi.fn(async (_url: string, init?: RequestInit) => {
      expect(RecordSchema.safeParse(JSON.parse(String(init?.body))).success).toBe(true);
      return new Response(JSON.stringify({ ok: true, stored: true, store: 'x' }));
    });
    vi.stubGlobal('fetch', fetchMock);
    const answers = { answers: { age: '20–24', education: 'Master’s, in progress', source: 'Other' }, other: { source: 'poster' }, durationMs: 1000 };
    const no = createLogger({ sessionId: 's1', condition: null });
    expect((await sendProfile(no, answers)).stored).toBe(false);
    expect(fetchMock).not.toHaveBeenCalled();
    const yes = createLogger({ sessionId: 's2', condition: null });
    yes.setConsent(true);
    expect((await sendProfile(yes, answers)).stored).toBe(true);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body)).kind).toBe('profile');
  });
});
