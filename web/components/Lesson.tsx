'use client';

import { useEffect, useRef, useState, type ComponentType } from 'react';
import { GiftProvider, useGifts } from '@/components/GiftProvider';
import { Garden } from '@/components/garden/Garden';
import { DebugBar } from '@/components/DebugBar';
import { Header } from '@/components/Header';
import { LoggerProvider, useLogger } from '@/components/LoggerProvider';
import { SessionLog } from '@/components/SessionLog';
import { Explain, Formula } from '@/components/steps/Formula';
import { Hook } from '@/components/steps/Hook';
import { End, Welcome, Why } from '@/components/steps/Intro';
import { Consent } from '@/components/steps/Consent';
import { Profile } from '@/components/steps/Profile';
import { Lab } from '@/components/steps/Lab';
import { Posttest } from '@/components/steps/Posttest';
import { Reflection } from '@/components/steps/Reflection';
import { Pretest } from '@/components/steps/Pretest';
import type { StepProps } from '@/components/steps/types';
import { Vectors } from '@/components/steps/Vectors';
import { STEP_ORDER, type StepId } from '@/content/steps';
import type { Condition } from '@/lib/condition';
import { pastedField } from '@/lib/integrity';
import { canGoBack, warnsBeforeLeaving } from '@/lib/nav';

const VIEWS: Record<StepId, ComponentType<StepProps>> = {
  welcome: Welcome,
  consent: Consent,
  profile: Profile,
  pretest: Pretest,
  hook: Hook,
  why: Why,
  vectors: Vectors,
  lab: Lab,
  formula: Formula,
  explain: Explain,
  posttest: Posttest,
  reflection: Reflection,
};

export function Lesson({ initialCondition, debug = false, participantId = null }: {
  /** null: no ?condition= in the link; the experimenter assigns it at the end of the pre-test. */
  initialCondition: Condition | null;
  debug?: boolean;
  participantId?: string | null;
}) {
  return (
    <LoggerProvider condition={initialCondition} participantId={participantId} debug={debug}>
      <GiftProvider>
        <LessonInner initialCondition={initialCondition} debug={debug} />
      </GiftProvider>
    </LoggerProvider>
  );
}

/**
 * Stamps events with the current step. Rendered before the steps so its effects run first:
 * a step's own effects (the lab names its experiment) can then refine the stamp.
 */
function MissionTracker({ id }: { id: StepId | null }) {
  const logger = useLogger();
  useEffect(() => {
    if (!id) return;
    logger.setMission(id);
    logger.log('mission_start');
    return () => {
      logger.setMission(id);
      logger.log('mission_end');
    };
  }, [id, logger]);
  return null;
}

/** Steps without the garden: the welcome, consent, profile and pre-test screens (it comes back for the post-test, to celebrate the end). */
const NO_GARDEN: StepId[] = ['welcome', 'consent', 'profile', 'pretest'];

function LessonInner({ initialCondition, debug }: { initialCondition: Condition | null; debug: boolean }) {
  const logger = useLogger();
  const { win } = useGifts();
  const [condition, setCondition] = useState<Condition | null>(initialCondition);
  const [index, setIndex] = useState(0);
  // Steps already opened stay mounted (hidden), so going back shows them as the learner left them.
  const [visited, setVisited] = useState<number[]>([0]);
  const [logOpen, setLogOpen] = useState(false);
  // Bumped by the debug "Reset step" button: a new key remounts that step with fresh state.
  const [resets, setResets] = useState<Partial<Record<StepId, number>>>({});
  const id = index < STEP_ORDER.length ? STEP_ORDER[index] : null;

  // The browser's own "Leave site?" dialog. Its text cannot be changed: the pre-test intro explains why.
  const warnOnLeave = warnsBeforeLeaving(index);
  useEffect(() => {
    if (!warnOnLeave) return;
    const warn = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [warnOnLeave]);

  // Unsupervised sessions: log pastes into text fields (field and length, never the text) and leaving the tab.
  const step = useRef<StepId | 'end'>('welcome');
  useEffect(() => { step.current = id ?? 'end'; }, [id]);
  useEffect(() => {
    const onPaste = (e: ClipboardEvent) => {
      const field = pastedField(e.target);
      if (field) logger.log('text_paste', { step: step.current, field, chars: e.clipboardData?.getData('text').length ?? 0 });
    };
    const onVisibility = () => logger.log(document.hidden ? 'tab_hidden' : 'tab_visible', { step: step.current });
    document.addEventListener('paste', onPaste);
    document.addEventListener('visibilitychange', onVisibility);
    return () => {
      document.removeEventListener('paste', onPaste);
      document.removeEventListener('visibilitychange', onVisibility);
    };
  }, [logger]);

  function show(to: number) {
    setIndex(to);
    if (!visited.includes(to)) setVisited([...visited, to]);
    window.scrollTo({ top: 0 });
  }
  function next(from: number) {
    win(STEP_ORDER[from]);
    show(from + 1);
  }
  function back() {
    if (!canGoBack(index)) return;
    logger.log('nav_back', { from: id, to: STEP_ORDER[index - 1] });
    show(index - 1);
  }

  // Debug tools: no gifts are won by jumping, and the tests are no barrier.
  function goTo(i: number) {
    const to = Math.max(0, Math.min(i, STEP_ORDER.length));
    logger.log('debug_goto', { from: id ?? 'end', to: STEP_ORDER[to] ?? 'end' });
    show(to);
  }
  function resetStep() {
    if (!id) return;
    logger.log('debug_reset', { step: id });
    setResets({ ...resets, [id]: (resets[id] ?? 0) + 1 });
    window.scrollTo({ top: 0 });
  }

  function changeCondition(c: Condition) {
    setCondition(c);
    logger.setCondition(c);
    const url = new URL(window.location.href);
    url.searchParams.set('condition', c);
    window.history.replaceState(null, '', url);
  }

  return (
    <>
      <MissionTracker id={id} />
      <Header condition={condition ?? 'ai'} onConditionChange={changeCondition} step={id ?? 'posttest'} onOpenLog={() => setLogOpen(true)} debug={debug} />
      {/* With ?debug, room at the bottom so the fixed toolbar never covers the last button. */}
      <main className={`mx-auto max-w-7xl px-4 py-5 sm:py-8 ${debug ? 'pb-40 sm:pb-40' : ''}`}>
        {canGoBack(index) && (
          <button type="button" className="mb-3 text-sm text-muted underline hover:text-ink" onClick={back}>
            ← Back
          </button>
        )}
        {STEP_ORDER.map((stepId, i) => {
          if (!visited.includes(i)) return null;
          const View = VIEWS[stepId];
          return (
            // Showing a hidden step restarts its CSS animation, so going back slides in too.
            <div key={`${stepId}-${resets[stepId] ?? 0}`} hidden={i !== index} className="slide-in">
              <View
                // Only the welcome and the pre-test can run unassigned, and neither depends on the condition.
                condition={condition ?? 'ai'}
                onDone={() => next(i)}
                debug={debug}
                visible={i === index}
                assigned={initialCondition !== null}
                onAssign={changeCondition}
              />
            </div>
          );
        })}
        {!id && <div className="slide-in"><End /></div>}
      </main>
      {/* Byte's garden: from the hook on, through the post-test (he waits to celebrate the end with the learner). */}
      <Garden on={id === null || !NO_GARDEN.includes(id)} step={id ?? 'end'} />
      {debug && <DebugBar index={index} onGoTo={goTo} onReset={resetStep} />}
      <SessionLog open={logOpen} onClose={() => setLogOpen(false)} />
    </>
  );
}
