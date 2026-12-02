/**
 * The nightly re-plan (docs/design-v3.md, Calendar: "When: nightly for tomorrow"). One chrome.alarms alarm, at
 * NIGHTLY_HOUR local time, plans tomorrow with replanDay. The background worker only wires the alarm to runNightly.
 */
import { silentToken, type Identity } from "../calendar/freebusy";
import { stores, type PlanRun } from "../storage/db";
import { replanDay, type Day, type ReplanDeps } from "./replan";
import { studySoFarFromStorage } from "./studySoFar";
import { stressTapFromStorage } from "./stressTap";

export const NIGHTLY_ALARM = "nightly-plan";
/** 21:00 local. No setting names a time; the study window's default end is 22:00, so tomorrow is planned before it. */
export const NIGHTLY_HOUR = 21;

/** The part of chrome.alarms the nightly job uses. */
export interface Alarms {
  get(name: string): Promise<chrome.alarms.Alarm | undefined>;
  create(name: string, info: chrome.alarms.AlarmCreateInfo): Promise<void>;
}

/** The next NIGHTLY_HOUR:00 local strictly after `now`, in ms. A one-shot alarm re-armed each night keeps 21:00 across DST. */
export function nextNightly(now: Date): number {
  const t = new Date(now.getFullYear(), now.getMonth(), now.getDate(), NIGHTLY_HOUR);
  if (t.getTime() <= now.getTime()) t.setDate(t.getDate() + 1);
  return t.getTime();
}

/** Arms the alarm unless it already is (each worker start runs this). */
export async function ensureNightly(alarms: Alarms, now: Date): Promise<void> {
  if (!(await alarms.get(NIGHTLY_ALARM))) await alarms.create(NIGHTLY_ALARM, { when: nextNightly(now) });
}

const sameLocalDay = (a: Date, b: Date) =>
  a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();

/**
 * Which day an alarm plans. On time it plans tomorrow. Chrome fires a missed alarm once when it next starts; if that
 * is on a later local day than scheduled, the night's "tomorrow" has become today, so today is planned (from now).
 */
export const nightlyDay = (scheduledTime: number, now: Date): Day => (sameLocalDay(new Date(scheduledTime), now) ? "tomorrow" : "today");

/**
 * The alarm handler: re-arms the next night before anything else, so neither a database that will not open nor a
 * failed run can leave the extension without an alarm; then opens the database and runs. null when it would not open.
 */
export async function onNightlyAlarm(
  alarm: chrome.alarms.Alarm,
  o: { alarms: Alarms; now: Date; openDb: () => Promise<IDBDatabase>; identity?: Identity },
): Promise<PlanRun | null> {
  await o.alarms.create(NIGHTLY_ALARM, { when: nextNightly(o.now) });
  let db: IDBDatabase;
  try {
    db = await o.openDb();
  } catch (e) {
    console.error("Nightly plan: could not open the planner's data", e);
    return null;
  }
  return runNightly(alarm, { identity: o.identity, now: o.now, deps: { db, identity: o.identity, studySoFar: studySoFarFromStorage(db, o.now), tap: stressTapFromStorage(db) } });
}

/**
 * Runs one nightly alarm. A token is asked for only if the student clicked Connect before, and never with a prompt;
 * without one the plan is made and stored but nothing is written, and the run says why. A failure is stored as the
 * last run so the popup shows it.
 */
export async function runNightly(
  alarm: chrome.alarms.Alarm,
  o: { /** Default: Chrome's identity API, reached only through calendar/. */ identity?: Identity; now: Date; deps: ReplanDeps },
): Promise<PlanRun> {
  const day = nightlyDay(alarm.scheduledTime, o.now);
  try {
    const connected = (await stores(o.deps.db).settings.get("default"))?.calendar_connected === true;
    const token = connected ? await silentToken(o.identity) : null;
    const why = connected
      ? "Chrome had no Google sign-in for the planner at the nightly run. Open the popup and choose Connect Google Calendar"
      : "Google Calendar is not connected. Open the popup and choose Connect Google Calendar";
    return await replanDay({ day, now: o.now, token, why, deps: o.deps });
  } catch (e) {
    const run: PlanRun = {
      id: "last", ran_at: o.now.toISOString(), day, date: "", H: 0, source: "manual", lambda: 0, eu: null, total: null,
      courses: [], written: null, errors: [],
      message: `The nightly plan could not be worked out (${e instanceof Error ? e.message : String(e)}), so nothing was sent to Google Calendar.`,
    };
    await stores(o.deps.db).plan_run.put(run);
    return run;
  }
}
