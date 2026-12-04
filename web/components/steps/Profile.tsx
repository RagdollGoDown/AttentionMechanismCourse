'use client';

import { useEffect, useRef, useState } from 'react';
import { useLogger } from '@/components/LoggerProvider';
import { buttonClass, selectedClass } from '@/components/ui';
import type { StepProps } from '@/components/steps/types';
import { PROFILE, type ProfileQuestionId } from '@/content/steps';
import { sendProfile } from '@/lib/collect/send';

/**
 * Who the learner is, between consent and the pre-test, identical in both conditions. One choice per question
 * (each has "Prefer not to say"), so Continue opens once all are answered. The send runs in the background:
 * the lesson never waits on it, and the session log keeps the answers if it fails.
 */
export function Profile({ onDone }: StepProps) {
  const logger = useLogger();
  const [choices, setChoices] = useState<Partial<Record<ProfileQuestionId, string>>>({});
  const [others, setOthers] = useState<Partial<Record<ProfileQuestionId, string>>>({});
  const started = useRef(0);
  useEffect(() => { started.current = performance.now(); }, []);
  const complete = PROFILE.questions.every((q) => choices[q.id]);

  function submit() {
    const other = Object.fromEntries(
      PROFILE.questions
        .filter((q) => choices[q.id] === PROFILE.withText && (others[q.id] ?? '').trim())
        .map((q) => [q.id, (others[q.id] ?? '').trim()]),
    );
    const answers = { answers: choices, other, durationMs: Math.round(performance.now() - started.current) };
    logger.log('profile_submit', answers);
    void sendProfile(logger, answers);
    onDone();
  }

  return (
    <div className="mx-auto flex max-w-xl flex-col gap-5 py-6 sm:py-12">
      <header className="space-y-1">
        <h1 className="font-display text-[clamp(2rem,6vw,3rem)] font-extrabold leading-tight tracking-tight text-balance">{PROFILE.title}</h1>
        <p className="text-lg text-muted">{PROFILE.intro}</p>
      </header>
      <div className="space-y-6 rounded-2xl border border-line bg-card p-5">
        {PROFILE.questions.map((q) => (
          <fieldset key={q.id} className="space-y-2">
            <legend className="mb-2 font-semibold">{q.text}</legend>
            <div className="grid gap-2">
              {q.options.map((o) => (
                <label
                  key={o}
                  className={`flex cursor-pointer items-center gap-3 rounded-lg border-2 px-3 py-2 transition ${choices[q.id] === o ? selectedClass : 'border-line bg-card hover:border-cobalt/50'}`}
                >
                  <input
                    type="radio" name={`profile-${q.id}`} checked={choices[q.id] === o}
                    onChange={() => setChoices((all) => ({ ...all, [q.id]: o }))}
                    className="size-4 shrink-0 accent-cobalt"
                  />
                  {o}
                </label>
              ))}
            </div>
            {choices[q.id] === PROFILE.withText && (
              <input
                type="text" maxLength={100} placeholder={PROFILE.otherPlaceholder} aria-label={`${q.text} ${PROFILE.otherPlaceholder}`}
                value={others[q.id] ?? ''} onChange={(e) => setOthers((all) => ({ ...all, [q.id]: e.target.value }))}
                className="w-full rounded-lg border-2 border-line bg-card px-3 py-2 focus:border-cobalt focus:outline-none"
              />
            )}
          </fieldset>
        ))}
      </div>
      <div className="flex justify-center">
        <button type="button" className={`${buttonClass} px-6 py-3 text-base`} disabled={!complete} onClick={submit}>{PROFILE.cta}</button>
      </div>
    </div>
  );
}
