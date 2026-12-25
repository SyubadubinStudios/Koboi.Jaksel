import type { Element, TargetKind, WeaponStats } from '../contracts';

/** Element strength per target family. Missing pairs are neutral. */
const AFFINITY: Partial<Record<Element, Partial<Record<TargetKind, number>>>> = {
  fire: { beast: 1.4, construct: 1.35, machine: 0.8 },
  shock: { machine: 1.6, construct: 0.85 },
  spirit: { spirit: 2, human: 0.8, machine: 0.8 },
  cryo: { beast: 1.3, machine: 1.15 },
  blast: { construct: 1.5, machine: 1.25, spirit: 0.8 },
  spicy: { human: 1.5, spirit: 1.3 },
};
export const affinity = (e: Element, k: TargetKind): number => AFFINITY[e]?.[k] ?? 1;

export class WeaponState {
  ammo: number;
  cooldown = 0;
  reloading = 0;
  constructor(readonly stats: WeaponStats) { this.ammo = stats.magazine; }

  update(dt: number): boolean {
    this.cooldown = Math.max(0, this.cooldown - dt);
    if (this.reloading <= 0) return false;
    this.reloading -= dt;
    if (this.reloading > 0) return false;
    this.reloading = 0;
    this.ammo = this.stats.magazine;
    return true;
  }
  get ready(): boolean { return this.cooldown <= 0 && this.reloading <= 0 && this.ammo > 0; }
  startReload(factor = 1): boolean {
    if (this.reloading > 0 || this.ammo === this.stats.magazine) return false;
    this.reloading = this.stats.reload * factor;
    return true;
  }
}
