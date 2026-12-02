/**
 * The student's stress tap, stored and supplied to the planner (docs/design-v3.md, Inputs and evidence; node 16, Stress
 * now). A tap is direct evidence on Stress now and nothing else: whether it counts for a plan is decided in one place,
 * buildStressEvidence (a tap dated on the local day of the plan's `now`). The popup's live plan, "Plan today" and the
 * nightly worker all read taps through stressTapFromStorage, so they cannot disagree. Local only: IndexedDB, no network.
 */
import { localDay } from "../model/shared";
import type { Level3, StressTap } from "../model/v3/evidence";
import { stores, type StressTapRecord } from "../storage/db";

/** The record for a tap made at `now`: keyed by its local day, so a second tap that day replaces the first. */
export const tapRecord = (level: Level3, now: Date): StressTapRecord => ({ day: localDay(now.toISOString()), level, at: now.toISOString() });

/** The latest stored tap as the planner takes it, or null. Whether it is today's is buildStressEvidence's call. */
export const latestTap = (records: readonly StressTapRecord[]): StressTap | null => {
  const last = [...records].sort((a, b) => Date.parse(a.at) - Date.parse(b.at)).pop();
  return last ? { level: last.level, at: last.at } : null;
};

/** Stores a tap made at `now`. */
export const saveStressTap = (db: IDBDatabase, level: Level3, now: Date): Promise<StressTapRecord> => {
  const record = tapRecord(level, now);
  return stores(db).stress_tap.put(record).then(() => record);
};

/** The `deps.tap` hook of replanDay, from real storage: read on each call, so a tap made a moment ago is in the next plan. */
export const stressTapFromStorage =
  (db: IDBDatabase): (() => Promise<StressTap | null>) =>
  async () => latestTap(await stores(db).stress_tap.getAll());
