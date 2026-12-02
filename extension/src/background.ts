/**
 * MV3 background service worker: only wires chrome.alarms to the nightly re-plan (planner/nightly.ts). No DOM here,
 * and no sign-in prompt: the token is asked for with interactive: false.
 */
import { ensureNightly, NIGHTLY_ALARM, onNightlyAlarm } from "./planner/nightly";
import { openDb } from "./storage/db";

// Chrome may clear alarms on a browser restart, so the alarm is checked on every worker start, browser start and install.
const arm = () => ensureNightly(chrome.alarms, new Date());
void arm();
chrome.runtime.onStartup.addListener(() => void arm());
chrome.runtime.onInstalled.addListener(() => void arm());

// Registered synchronously at the top level, as MV3 requires. The promise is returned so tests can wait for the run.
chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name !== NIGHTLY_ALARM) return;
  return onNightlyAlarm(alarm, { alarms: chrome.alarms, now: new Date(), openDb: () => openDb() });
});
