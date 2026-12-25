/**
 * TSL building blocks. The shader graph is dynamically typed at heart (vec3 * float, swizzles, varargs) and the
 * published typings reject a lot of valid graphs, so the shader modules use this loosely typed view of it.
 */
import * as TSL from 'three/tsl';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type Node = any;
export const t = TSL as unknown as Record<keyof typeof TSL, Node>;
