import { createRoot } from "react-dom/client";
import { App } from "./App";
import { openDb, stores } from "../storage/db";
import { localDay } from "../model/shared";
import { connectCalendar, silentToken } from "../calendar/freebusy";
import { loadOnOpen } from "./open";
import { downloadJson, exportData } from "../storage/export";
import { planTodayFromStorage } from "../planner/studySoFar";

const root = createRoot(document.getElementById("root")!);
// A failed read shows a message instead of a blank popup.
const fail = (e: unknown) =>
  root.render(<p role="alert">Could not open your saved data: {e instanceof Error ? e.message : String(e)}</p>);
void openDb().then(async (db) => {
  const courseCache = stores(db).course_cache;
  const sessions = stores(db).study_session;
  const meta = stores(db).timer_meta;
  // First save records the first-use day (local); later saves keep it, even if sessions are deleted.
  const putSession: typeof sessions.put = async (x) => {
    await sessions.put(x);
    if (!(await meta.get("default"))) await meta.put({ id: "default", first_use: localDay(x.started_at) });
  };
  // page.html is the same app in a full tab (its body carries the class); the popup gets a button that opens it.
  const wide = document.body.classList.contains("page");
  root.render(
    <App
      wide={wide}
      onOpenInsights={wide ? undefined : () => void chrome.tabs.create({ url: chrome.runtime.getURL("page.html") })}
      load={(progress) => loadOnOpen(db, {}, progress)}
      availability={await stores(db).availability.get("default")}
      putAvailability={stores(db).availability.put}
      settings={await stores(db).settings.get("default")}
      saveSettings={stores(db).settings.put}
      initial={await courseCache.getAll()}
      save={courseCache.put}
      submissions={await stores(db).submission_history.getAll()}
      initialSessions={await sessions.getAll()}
      putSession={putSession}
      removeSession={sessions.delete}
      ownBlocks={await stores(db).own_block.getAll()}
      connect={() => connectCalendar()}
      silentConnect={() => silentToken()}
      overrides={await stores(db).study_override.getAll()}
      putOverride={stores(db).study_override.put}
      removeOverride={stores(db).study_override.delete}
      stressTaps={await stores(db).stress_tap.getAll()}
      putStressTap={stores(db).stress_tap.put}
      firstUse={(await meta.get("default"))?.first_use ?? null}
      planToday={(token) => planTodayFromStorage(db, token)}
      lastRun={await stores(db).plan_run.get("last")}
      onExport={async () => downloadJson(await exportData(db))}
    />,
  );
}).catch(fail);
