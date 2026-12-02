/**
 * Helpers v3 shares with the parked v2 model. They live here, not in the v2 files, so nothing on the active path
 * has to import v2 inference (issue #216). The v2 files re-export them, so their old import paths keep working.
 * Pure; no network tables.
 */
import type { Item, Submission } from "../canvas/load";

/** Calendar date (YYYY-MM-DD) of an instant in `tz` (default: the browser's timezone). */
export const localDay = (iso: string, tz?: string) =>
  new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(iso));

export interface LoadCuts {
  low_max: number;
  med_max: number;
}
export const LOAD_WINDOW_DAYS = 3;

/** Low at or below low_max, Med at or below med_max, else High. Fractional counts (θ·h added) are fine. */
export const loadState = (count: number, cuts: LoadCuts): "Low" | "Med" | "High" =>
  count <= cuts.low_max ? "Low" : count <= cuts.med_max ? "Med" : "High";

/**
 * Canvas deadlines on the 3 local days starting at `day` (YYYY-MM-DD): day through day+2, so Load today
 * uses today and Load tomorrow uses tomorrow. Counts dated items with points > 0 in every course, whatever
 * their submission state (like StudentLife). Labs count; undated items are skipped. Excused items never
 * reach `items` (the loader drops them). `days` is the window length W (v3 reads it from cpts-v3.json).
 */
export function deadlineCount(items: Item[], day: string, tz?: string, days: number = LOAD_WINDOW_DAYS): number {
  const end = new Date(Date.parse(day) + days * 86_400_000).toISOString().slice(0, 10);
  return items.filter((i) => i.due_at && (i.points ?? 0) > 0 && localDay(i.due_at, tz) >= day && localDay(i.due_at, tz) < end).length;
}

/**
 * One rounding rule for comparing a percent or fraction with a bin edge or a target, the same as `snap` in
 * eval/bsp_eval/decision.py: round to 9 decimals first, so a value within 1e-9 below the edge counts as on it.
 * Three items at 72% average to 71.99999999999997, which is on the 72 edge, not under it.
 */
export const snap = (x: number): number => Number(x.toFixed(9));

/** Units: c, G, R, t and item shares are fractions in [0, 1]; convert to percent only for display. */
export interface CourseStanding {
  /** Share of the course grade per item_id, fractions. */
  itemShare: Record<string, number>;
  /** Sum of shares of items that count and are graded. */
  G: number;
  /** Share still to be earned, 1 - G, clamped at 0 (extra-credit weights can sum past 1). */
  R: number;
  /** Weighted mean score fraction on graded work; 0 when nothing is graded. */
  c: number;
}

/**
 * Item share = group weight split by points within the group (points share of the course when there
 * are no weighted groups). Excused and ungraded items (no submission, or score null) are excluded from G.
 * shortcut: excused items carry no submission, so they stay in R; the bound is then slightly conservative.
 */
export function courseStanding(items: Item[], submissions: Submission[]): CourseStanding {
  const groupWeight = new Map<number, number>(); // percent; the loader splits it equally, so the sum recovers it
  const groupPoints = new Map<number, number>();
  for (const it of items) {
    if (it.group_id == null || it.weight_is_fallback) continue;
    groupWeight.set(it.group_id, (groupWeight.get(it.group_id) ?? 0) + (it.weight ?? 0));
    groupPoints.set(it.group_id, (groupPoints.get(it.group_id) ?? 0) + (it.points ?? 0));
  }
  const itemShare: Record<string, number> = {};
  for (const it of items) {
    const gp = it.group_id == null ? 0 : (groupPoints.get(it.group_id) ?? 0);
    itemShare[it.item_id] =
      it.weight_is_fallback || gp <= 0 || it.group_id == null
        ? (it.weight ?? 0) / 100
        : ((groupWeight.get(it.group_id) ?? 0) / 100) * ((it.points ?? 0) / gp);
  }
  let G = 0;
  let earned = 0;
  for (const s of submissions) {
    if (s.score == null || !(s.item_id in itemShare)) continue;
    G += itemShare[s.item_id];
    earned += itemShare[s.item_id] * s.score;
  }
  return { itemShare, G, R: Math.max(0, 1 - G), c: G > 0 ? earned / G : 0 };
}

export interface Bound {
  p: 0 | 1;
  reason: "out of reach" | "already locked in";
  c: number; // fraction
  G: number; // fraction
  R: number; // fraction
  target: number; // fraction
}

/**
 * Null when the target lies between the bounds.
 * @param c mean score on graded work, fraction. @param G graded share, fraction. @param target t, fraction.
 */
export function bound(c: number, G: number, target: number): Bound | null {
  const R = Math.max(0, 1 - G);
  const n = { c, G, R, target };
  const t = snap(target); // floor c * G and ceiling c * G + R meet the target on the snapped scale (see `snap`)
  if (snap(c * G + R) < t) return { p: 0, reason: "out of reach", ...n };
  if (snap(c * G) >= t) return { p: 1, reason: "already locked in", ...n };
  return null;
}
