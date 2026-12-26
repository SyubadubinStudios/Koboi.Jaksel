import { type AnimationAction, AnimationMixer, Group, LoopOnce, LoopRepeat, type Object3D } from 'three';
import { Assets } from '../engine/Assets';
import { type ActorLook, type Materials, newLook } from '../shaders/materials';

/** A rigged model plus its animation state. Pooled by ActorPool, because skinned clones are expensive to create. */
export class ActorView {
  readonly root = new Group();
  readonly look: ActorLook = newLook();
  readonly mixer: AnimationMixer;
  private readonly actions = new Map<string, AnimationAction>();
  private current: AnimationAction | null = null;
  clip = '';

  constructor(readonly name: string, readonly rig: 'humanoid' | 'quad', model: Object3D, assets: Assets, mats: Materials, shadows: boolean) {
    this.root.add(model);
    this.mixer = new AnimationMixer(model);
    for (const { mesh, slot, pbr } of Assets.skins(model)) {
      mesh.material = mats.forActor(slot, pbr);
      mesh.userData['look'] = this.look;
      mesh.castShadow = shadows; mesh.receiveShadow = false; mesh.frustumCulled = false;
    }
    for (const [id, clip] of assets.clipsFor(name, model, rig)) this.actions.set(id, this.mixer.clipAction(clip));
  }

  has(clip: string): boolean { return this.actions.has(clip); }
  duration(clip: string): number { return this.actions.get(clip)?.getClip().duration ?? 1; }

  /** Cross-fade to a clip. `seconds` stretches one-shot clips so their impact matches the simulation. */
  play(clip: string, opts: { once?: boolean; fade?: number; seconds?: number; speed?: number; restart?: boolean } = {}): void {
    const a = this.actions.get(clip) ?? this.actions.get('idle');
    if (!a || (this.clip === clip && !opts.restart)) { if (a) a.timeScale = opts.speed ?? (opts.seconds ? a.getClip().duration / opts.seconds : a.timeScale); return; }
    this.clip = clip;
    a.reset();
    a.setLoop(opts.once ? LoopOnce : LoopRepeat, opts.once ? 1 : Infinity);
    a.clampWhenFinished = !!opts.once;
    a.timeScale = opts.speed ?? (opts.seconds ? a.getClip().duration / opts.seconds : 1);
    a.enabled = true; a.setEffectiveWeight(1).play();
    if (this.current && this.current !== a) this.current.crossFadeTo(a, opts.fade ?? 0.14, false);
    this.current = a;
  }

  reset(): void {
    this.mixer.stopAllAction(); this.current = null; this.clip = '';
    Object.assign(this.look, { flash: 0, dissolve: 0, opacity: 1, holo: 0, heat: 0, ice: 0 });
    this.look.tint.setRGB(1, 1, 1);
    this.root.scale.setScalar(1); this.root.rotation.set(0, 0, 0);
  }
}

export class ActorPool {
  private readonly free = new Map<string, ActorView[]>();
  constructor(private readonly assets: Assets, private readonly mats: Materials, private readonly parent: Group, private readonly shadows: boolean) {}

  /** Create `count` instances up front, so nothing is cloned or compiled during a fight. */
  async warm(name: string, rig: 'humanoid' | 'quad', count: number): Promise<void> {
    const list = this.free.get(name) ?? [];
    this.free.set(name, list);
    while (list.length < count) list.push(this.create(name, rig, await this.assets.model(name)));
  }
  private create(name: string, rig: 'humanoid' | 'quad', model: Object3D): ActorView { return new ActorView(name, rig, model, this.assets, this.mats, this.shadows); }

  take(name: string): ActorView | null {
    const v = this.free.get(name)?.pop() ?? null;
    if (v) { v.reset(); this.parent.add(v.root); }
    return v;
  }
  give(v: ActorView): void {
    this.parent.remove(v.root);
    v.mixer.stopAllAction();
    this.free.get(v.name)?.push(v);
  }
  /** Put one of each model in the scene, so compileAsync sees every pipeline. */
  showAll(on: boolean): void { for (const list of this.free.values()) { const v = list[0]; if (!v) continue; if (on) this.parent.add(v.root); else this.parent.remove(v.root); } }
}
