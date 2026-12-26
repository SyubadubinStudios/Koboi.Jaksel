import { Color, Group, Mesh, Vector3 } from 'three';
import type { PlayerSim } from '../combat/GameSim';
import type { Assets } from '../engine/Assets';
import { damp } from '../engine/math';
import type { Materials } from '../shaders/materials';

const BIG = new Set(['launcher', 'cannon', 'shotgun', 'flamethrower', 'rifle', 'ultimate']);

/** First-person weapon: follows the aim point, kicks on fire, dips to reload and swap. */
export class WeaponView {
  readonly root = new Group();
  private readonly hand = new Group();
  private readonly models = new Map<string, { group: Group; muzzle: Vector3; big: boolean }>();
  private current = '';
  private kick = 0;
  private swap = 0;
  private dip = 0;
  private bob = 0;
  private spin = 0;

  constructor(assets: Assets, mats: Materials, player: PlayerSim, private readonly side: 1 | -1, private readonly dual: boolean) {
    const finish = new Color(player.config.finish ?? '#ffffff');
    const build = (name: string): Group => { const g = new Group(); for (const p of assets.kit(name).parts) { const m = new Mesh(p.geometry, mats.forWeapon(p.slot, p.pbr)); m.frustumCulled = false; m.renderOrder = 2; m.userData['finish'] = finish; g.add(m); } return g; };
    this.hand.add(build('hand'));
    this.root.add(this.hand);
    for (const w of player.weapons) {
      const s = w.stats, group = build(s.model), box = assets.kit(s.model).box;
      group.visible = false;
      this.root.add(group);
      this.models.set(s.id, { group, muzzle: new Vector3(0, 0.012, box.min.z), big: BIG.has(s.sound) });
    }
    if (side < 0) this.root.scale.x = -1;
  }

  fire(power: number): void { this.kick = Math.min(1.6, this.kick + power); this.spin = 0.6; }

  update(dt: number, p: PlayerSim, moving: number, crouch: number, sway: number): void {
    const id = p.weapon.stats.id;
    if (id !== this.current) {
      if (this.current) this.swap = 1;
      const old = this.models.get(this.current); if (old) old.group.visible = false;
      this.current = id;
      this.models.get(id)!.group.visible = true;
    }
    const big = this.models.get(id)!.big, w = p.weapon;
    this.kick = damp(this.kick, 0, 11, dt); this.swap = damp(this.swap, 0, 8, dt); this.spin = damp(this.spin, 0, 6, dt);
    this.dip = damp(this.dip, w.reloading > 0 ? 1 : 0, 10, dt);
    this.bob += dt * moving * 8.5;
    const x = p.input.x, y = p.input.y, out = this.dual ? 0.3 : 0.25, phase = w.reloading > 0 ? 1 - w.reloading / Math.max(0.01, w.stats.reload) : 0;
    this.root.position.set(
      this.side * (out + (big ? 0.03 : 0)) + x * 0.09 + Math.cos(this.bob * 0.5) * 0.006 * moving,
      -0.235 - (big ? 0.02 : 0) + y * 0.05 - this.swap * 0.3 - this.dip * 0.11 - crouch * 0.09 + Math.sin(this.bob) * 0.006 * moving,
      (big ? -0.5 : -0.6) + this.kick * 0.075,
    );
    this.root.rotation.set(y * 0.34 + this.kick * 0.24 - this.dip * 0.55 - this.swap * 0.7, -x * 0.5 + this.side * 0.05, -x * 0.1 - sway * 0.08 + this.dip * 0.5 * this.side + Math.sin(phase * Math.PI * 2) * 0.15 * this.dip, 'YXZ');
  }

  /** Muzzle in world space, for flashes, tracers and shell ejection. */
  muzzle(out: Vector3): Vector3 { this.root.updateWorldMatrix(true, false); return out.copy(this.models.get(this.current)?.muzzle ?? out.set(0, 0, -0.3)).applyMatrix4(this.root.matrixWorld); }
}
