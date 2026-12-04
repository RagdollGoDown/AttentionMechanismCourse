import { describe, expect, it, vi } from 'vitest';

const generateText = vi.fn<(opts: Record<string, unknown>) => Promise<{ output: object }>>(async () => ({ output: {} }));
vi.mock('ai', async (orig) => ({ ...(await orig<typeof import('ai')>()), generateText }));

const { llmFor } = await import('@/lib/tutor/getFeedback');

describe('llmFor', () => {
  it("turns Claude's thinking off: it used the whole output budget, so replies fell back to the offline tutor", async () => {
    await llmFor('anthropic/claude-haiku-5.5', { AI_GATEWAY_API_KEY: 'x' })!('system', 'prompt', new AbortController().signal);
    expect(generateText.mock.calls[0][0]).toMatchObject({
      maxOutputTokens: 1024,
      providerOptions: { anthropic: { thinking: { type: 'disabled' } } },
    });
  });
});
