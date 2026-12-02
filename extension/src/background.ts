/**
 * MV3 background service worker: only wires chrome.alarms to the nightly re-plan (planner/nightly.ts). No DOM here,
 * and no sign-in prompt: the token is asked for with interactive: false.
 */
import { ensureNightly, NIGHTLY_ALARM, runNightly } from "./planner/nightly";
import { openDb } from "./storage/db";

void ensureNightly(chrome.alarms, new Date());

// Registered synchronously at the top level, as MV3 requires. The promise is returned so tests can wait for the run.
chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name !== NIGHTLY_ALARM) return;
  return openDb().then((db) => runNightly(alarm, { alarms: chrome.alarms, now: new Date(), deps: { db } }));
});
