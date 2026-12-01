/** Modules on an exam (K): 3 to 8 (docs/design-v3.md, Inputs and evidence). */
export const MIN_MODULES = 3;
export const MAX_MODULES = 8;

export type ModuleCheck =
  | { ok: true; modules: number[]; /** Set when the choice was capped. */ message?: string }
  | { ok: false; message: string };

/**
 * Checks the modules chosen for an exam. Fewer than 3 is rejected with a message. More than 8 is capped
 * at the 8 most recently released, with a message. Release order is unlock_at when every chosen module
 * has one, else Canvas order (`all` is in Canvas order). The result keeps Canvas order.
 */
export function checkExamModules(chosen: number[], all: { id: number; unlock_at?: string | null }[]): ModuleCheck {
  const ids = [...new Set(chosen)];
  if (ids.length < MIN_MODULES) {
    return { ok: false, message: `An exam needs at least ${MIN_MODULES} modules; ${ids.length} chosen. Choose at least ${MIN_MODULES}.` };
  }
  const pos = new Map(all.map((m, i) => [m.id, i]));
  const at = (id: number) => pos.get(id) ?? -1;
  const unlock = new Map(all.map((m) => [m.id, m.unlock_at ? Date.parse(m.unlock_at) : NaN]));
  const byDate = ids.every((id) => !Number.isNaN(unlock.get(id) ?? NaN));
  const released = (a: number, b: number) => (byDate && unlock.get(a) !== unlock.get(b) ? unlock.get(a)! - unlock.get(b)! : at(a) - at(b));
  const modules = [...ids].sort(released).slice(-MAX_MODULES).sort((a, b) => at(a) - at(b));
  if (ids.length <= MAX_MODULES) return { ok: true, modules };
  return {
    ok: true,
    modules,
    message: `Only ${MAX_MODULES} modules count per exam; kept the ${MAX_MODULES} most recently released and left out ${ids.length - MAX_MODULES}.`,
  };
}
