import { Box3, Color, DirectionalLight, Group, HemisphereLight, type Light, Mesh, PerspectiveCamera, Scene, type Texture, Vector3 } from 'three';
import type { WebGPURenderer } from 'three/webgpu';
import type { Assets } from '../engine/Assets';
import { QUALITY } from '../engine/Quality';
import { U, lightColor } from '../shaders/globals';
import { Materials } from '../shaders/materials';
import { studioReflection } from '../shaders/sky';
import { ActorView } from './ActorView';

/** Turntable for the shop and the enemy album: one model on a transparent background. */
export class PreviewScene {
  readonly scene = new Scene();
  readonly camera = new PerspectiveCamera(32, 1, 0.01, 60);
  private readonly mats = new Materials(QUALITY.high);
  private readonly envTex: Texture;
  private readonly stage = new Group();
  private actor: ActorView | null = null;
  /** Resting angle; the stage swings around it so the readable side is always in view. */
  private facing = 0;
  private swing = 0.8;
  private time = 0;
  private token = 0;

  private readonly lights: { light: Light; power: number }[];

  constructor(private readonly renderer: WebGPURenderer, private readonly assets: Assets) {
    const key = new DirectionalLight('#fff4e4', 3.2), rim = new DirectionalLight('#ffd6e8', 1.8), fill = new DirectionalLight('#8cb8ff', 1.3);
    key.position.set(3, 5, 5); rim.position.set(-4, 3, -5); fill.position.set(-5, 1, 4);
    this.lights = [key, rim, fill, new HemisphereLight('#b8c8e8', '#2a2632', 1.2)].map((light) => ({ light, power: light.intensity }));
    this.scene.add(...this.lights.map((l) => l.light), this.stage);
    this.envTex = studioReflection() as Texture;
    this.scene.environment = this.envTex;
    this.scene.environmentIntensity = 0.9;
    U.rim.value.set(new Color('#d0d8ff')); U.rimPower.value = 0.35; U.lamp.value = 1; U.wet.value = 0; U.glitch.value = 0;
    for (const c of lightColor) c.setScalar(0);
  }

  async show(kind: 'weapon' | 'enemy' | 'boss' | 'item', model: string, rig: 'humanoid' | 'quad', height: number, silhouette = false): Promise<void> {
    const token = ++this.token;
    // Undiscovered entries appear as an outline: no key light, glow off, only the rim.
    this.lights.forEach(({ light, power }, i) => (light.intensity = silhouette ? (i === 1 ? power * 0.5 : 0) : power));
    this.scene.environmentIntensity = silhouette ? 0 : 0.9;
    U.lamp.value = silhouette ? 0 : 1;
    await this.assets.load();
    if (kind === 'weapon' || kind === 'item') {
      const kit = this.assets.kit(model), g = new Group(), c = kit.box.getCenter(new Vector3()), size = kit.box.getSize(new Vector3()).length();
      for (const p of kit.parts) { const m = new Mesh(p.geometry, this.mats.forWeapon(p.slot, p.pbr)); m.position.copy(c).negate(); g.add(m); }
      if (token !== this.token) return;
      this.clear(); this.stage.add(g); this.frame(0, size * 1.45, 0.08); this.facing = 1.2; this.swing = 0.75; this.time = 0;
      return;
    }
    const o = await this.assets.model(model);
    if (token !== this.token) return;
    this.clear();
    this.actor = new ActorView(model, rig, o, this.assets, this.mats, false);
    this.actor.play('idle');
    this.actor.mixer.update(0.01);
    this.stage.rotation.y = 0;
    this.stage.add(this.actor.root);
    this.stage.updateMatrixWorld(true);
    // Horns, crowns and carried props reach past the nominal height, so measure the posed model.
    const box = new Box3().setFromObject(this.actor.root), size = box.getSize(new Vector3());
    const tall = Math.min(height * 2, Math.max(height, size.y)), wide = Math.min(height * 3, Math.max(size.x, size.z));
    this.frame(box.isEmpty() ? height / 2 : (box.min.y + box.max.y) / 2, Math.max(tall * 1.36, (wide * 1.9) / Math.max(1, this.camera.aspect)), 0.06);
    this.facing = 0; this.swing = 0.7; this.time = 0;
  }
  private clear(): void { this.stage.clear(); this.actor = null; }
  private frame(y: number, size: number, lift: number): void {
    // Upright phones: fit the width, and move the model up into the gap above the details.
    if (this.camera.aspect < 1) { size /= this.camera.aspect * 1.25; y -= size * 0.17; }
    const d = size / 2 / Math.tan((this.camera.fov * Math.PI) / 360);
    this.camera.position.set(0, y + size * lift, d); this.camera.lookAt(0, y, 0); this.camera.near = d * 0.05; this.camera.far = d * 6; this.camera.updateProjectionMatrix();
  }
  update(dt: number): void { this.time += dt; this.stage.rotation.y = this.facing + Math.sin(this.time * 0.7) * this.swing; this.actor?.mixer.update(dt); }
  render(): void { this.renderer.render(this.scene, this.camera); }
  dispose(): void { this.token++; this.clear(); this.scene.environment = null; this.envTex.dispose(); this.mats.dispose(); }
}
