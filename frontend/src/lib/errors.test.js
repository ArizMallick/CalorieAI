import { describe, expect, it } from 'vitest';
import { extractApiError } from './errors';

describe('extractApiError', () => {
  it('returns detail.message when present', () => {
    const err = { response: { data: { detail: { message: 'Bad request' } } } };
    expect(extractApiError(err, 'Fallback')).toBe('Bad request');
  });

  it('returns plain detail string when present', () => {
    const err = { response: { data: { detail: 'Unauthorized' } } };
    expect(extractApiError(err, 'Fallback')).toBe('Unauthorized');
  });

  it('returns fallback when no detail exists', () => {
    expect(extractApiError({}, 'Fallback')).toBe('Fallback');
  });
});
