import { expect, test } from 'vitest';
import { RATE, babble } from '../src/audio/synth';

test('gibberish speech has the expected length and stays inside the signal range', () => {
  let n = 0;
  const b = babble(140, 8, () => (n = (n * 0.61803 + 0.37) % 1));
  expect(b.length / RATE).toBeCloseTo(8 * 0.092 + 0.08, 2);
  let peak = 0, energy = 0;
  for (const v of b) { peak = Math.max(peak, Math.abs(v)); energy += v * v; }
  expect(peak).toBeLessThanOrEqual(0.5001);
  expect(Math.sqrt(energy / b.length)).toBeGreaterThan(0.04);
});
