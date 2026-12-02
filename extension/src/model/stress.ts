// Parked (v2). Not on the active path since 2026-12-01; kept as history. See docs/design-v3.md, Out of scope and future work.
/**
 * Load evidence and the stress curve S(h) (docs/design-v2.md, Stress). Pure. Stress never feeds back
 * into P(grade); it only prices the plan. Cut points come from cpts.json `cut_points`.
 */
import { THETA } from "./constants";
import { loadState, type LoadCuts } from "./shared";
import { stressNext, type Tables } from "./infer";

// loadState, deadlineCount and LoadCuts moved to ./shared (v3 uses them); re-exported so the v2 import paths keep working.
export { deadlineCount, LOAD_WINDOW_DAYS, loadState, type LoadCuts } from "./shared";

/**
 * S(h) for h = 0..H: E[stress next | stress now, Load tomorrow + θh]. Load today is evidence for Stress now;
 * a tapped `stressNow` is evidence too, otherwise the network infers it.
 */
export function stressCurve(
  cpts: Tables & { cut_points: { load_deadlines_next_3_days: LoadCuts } },
  o: { loadToday: number; loadTomorrow: number; H: number; stressNow?: "Low" | "Med" | "High"; theta?: number },
): number[] {
  const cuts = cpts.cut_points.load_deadlines_next_3_days;
  const theta = o.theta ?? THETA;
  return Array.from({ length: o.H + 1 }, (_, h) =>
    stressNext(cpts, {
      LoadToday: loadState(o.loadToday, cuts),
      LoadTomorrow: loadState(o.loadTomorrow + theta * h, cuts),
      ...(o.stressNow && { StressNow: o.stressNow }),
    }),
  );
}
