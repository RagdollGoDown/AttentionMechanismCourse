import { describe, expect, it } from 'vitest';
import { buildSubmission, isAnswered, parseNumber, scoreItem, type Item } from '@/lib/assessment';

const choice: Item = { id: 'c', goal: 'prereq', kind: 'choice', prompt: '', options: ['a', 'b', "I don't know"], correct: 1 };
const background: Item = { id: 'bg', goal: 'background', kind: 'choice', prompt: '', options: ['yes', 'no'], correct: null };
const match: Item = { id: 'm', goal: 'LG1', kind: 'match', prompt: '', options: ['x', 'y', 'z'], rows: [{ label: 'Q', correct: 2 }, { label: 'K', correct: 0 }] };
const number: Item = { id: 'n', goal: 'prereq', kind: 'number', prompt: '', fields: [{ label: 'x', answer: 10, tol: 0.001 }] };
const text: Item = { id: 't', goal: 'LG1', kind: 'text', prompt: '', rubric: [{ id: 'a', text: '' }, { id: 'b', text: '' }] };

describe('scoreItem', () => {
  it('choice: 1 for the right option, 0 otherwise; background is not scored', () => {
    expect(scoreItem(choice, { choice: 1 })).toEqual({ score: 1, max: 1 });
    expect(scoreItem(choice, { choice: 2 })).toEqual({ score: 0, max: 1 });
    expect(scoreItem(choice, {})).toEqual({ score: 0, max: 1 });
    expect(scoreItem(background, { choice: 0 })).toEqual({ score: null, max: 0 });
  });

  it('match: one point per row', () => {
    expect(scoreItem(match, { picks: [2, 1] })).toEqual({ score: 1, max: 2 });
    expect(scoreItem(match, { picks: [2, 0] })).toEqual({ score: 2, max: 2 });
  });

  it('number: tolerance and decimal comma', () => {
    for (const raw of ['10', '10,0', ' 10.0 ']) expect(scoreItem(number, { raw: [raw] }).score).toBe(1);
    for (const raw of ['11', '-10', 'abc', '']) expect(scoreItem(number, { raw: [raw] }).score).toBe(0);
    expect(scoreItem(number, { raw: ['10'], dontKnow: true }).score).toBe(0);
  });

  it('text: left for the rubric scorers', () => {
    expect(scoreItem(text, { text: 'anything' })).toEqual({ score: null, max: 2 });
  });
});

describe('isAnswered', () => {
  it('needs every part, or "I don\'t know"', () => {
    expect(isAnswered(choice, {})).toBe(false);
    expect(isAnswered(choice, { choice: 0 })).toBe(true);
    expect(isAnswered(match, { picks: [1, null] })).toBe(false);
    expect(isAnswered(match, { picks: [1, 0] })).toBe(true);
    expect(isAnswered(number, { raw: [' '] })).toBe(false);
    expect(isAnswered(number, { dontKnow: true })).toBe(true);
    expect(isAnswered(text, { text: '  ' })).toBe(false);
  });
});

describe('buildSubmission', () => {
  it('scores by goal, counts rubric points as pending, and keeps answers and times', () => {
    const items = [background, choice, match, number, text];
    const sub = buildSubmission('pre', items, { c: { choice: 1 }, m: { picks: [2, 2] }, t: { text: 'hi' } }, { c: { first: 100, last: 900 } }, 5000);
    expect(sub.byGoal.LG1).toEqual({ score: 1, max: 2, pending: 2 });
    expect(sub.byGoal.prereq).toEqual({ score: 1, max: 2, pending: 0 });
    expect(sub.byGoal.background).toEqual({ score: 0, max: 0, pending: 0 });
    expect(sub.items.find((i) => i.id === 'c')).toMatchObject({ answered: true, firstMs: 100, lastMs: 900 });
    expect(sub.items.find((i) => i.id === 'n')).toMatchObject({ answered: false, firstMs: null, score: 0 });
    expect(sub.msTotal).toBe(5000);
  });
});

describe('parseNumber', () => {
  it.each([
    ['10', 10], ['0,73', 0.73], [' .73 ', 0.73], ['−1.5', -1.5], ['-2', -2], ['', null], ['abc', null], ['1.2.3', null], ['73 %', null],
  ] as [string, number | null][])('%j → %j', (raw, expected) => expect(parseNumber(raw)).toBe(expected));
});
