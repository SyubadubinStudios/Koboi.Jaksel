/**
 * Four-point light-gun calibration. The player shoots targets at the four corners of an inner rectangle; the
 * homography maps what the gun reported to where the targets really were.
 */
export const TARGETS: readonly [number, number][] = [[0.1, 0.1], [0.9, 0.1], [0.9, 0.9], [0.1, 0.9]];

/** Solve the 3x3 matrix (row-major, last element 1) from four reported points: [x0, y0, ... x3, y3] in 0..1. */
export function homography(raw: readonly number[]): number[] | null {
  const a: number[][] = [];
  for (let i = 0; i < 4; i++) {
    const x = raw[i * 2]!, y = raw[i * 2 + 1]!, [u, v] = TARGETS[i]!;
    a.push([x, y, 1, 0, 0, 0, -u * x, -u * y, u], [0, 0, 0, x, y, 1, -v * x, -v * y, v]);
  }
  for (let c = 0; c < 8; c++) {
    let p = c;
    for (let r = c + 1; r < 8; r++) if (Math.abs(a[r]![c]!) > Math.abs(a[p]![c]!)) p = r;
    if (Math.abs(a[p]![c]!) < 1e-9) return null;
    [a[c], a[p]] = [a[p]!, a[c]!];
    for (let r = 0; r < 8; r++) if (r !== c) { const k = a[r]![c]! / a[c]![c]!; for (let j = c; j < 9; j++) a[r]![j]! -= k * a[c]![j]!; }
  }
  return [...a.map((r, i) => r[8]! / r[i]!), 1];
}
export function applyHomography(h: readonly number[], x: number, y: number): [number, number] {
  const w = h[6]! * x + h[7]! * y + 1;
  return [(h[0]! * x + h[1]! * y + h[2]!) / w, (h[3]! * x + h[4]! * y + h[5]!) / w];
}
