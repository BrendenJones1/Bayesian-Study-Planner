/**
 * Development preview of the popup with sample data: `npm run dev`, then open /preview.html. It seeds its own
 * IndexedDB database (bsp-preview) with the test fixture courses and renders the same App as the extension, with no
 * Canvas and no Google. It is not a build input (vite.config.ts), so it never ships in dist/.
 * `?tab=timer|courses|settings` opens on that section; `?view=page` shows the full-page view with Insights.
 */
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { course } from "../planner/planDay.fixture";
import { planTodayFromStorage } from "../planner/studySoFar";
import { openDb, stores } from "../storage/db";

const DAY = 86_400_000;
const inDays = (n: number) => new Date(Date.now() + n * DAY).toISOString().slice(0, 10);
const ago = (n: number) => new Date(Date.now() - n * DAY).toISOString();

void (async () => {
  const db = await openDb("bsp-preview");
  const s = stores(db);
  const sample = [
    course(1, "MATH_O 100 001 2026W1", inDays(7)),
    course(2, "STAT_O 230 001 2026W1", inDays(5)),
    course(3, "COSC_O 121 001 2026W1", inDays(5)),
    course(4, "PHYS_O 111 001 2026W1", inDays(9), [0.1, 0.1, 0.1, 0.1, 0.1, 0.1]), // 72% is out of reach
  ];
  for (const f of sample) {
    await s.course_cache.put(f.course);
    for (const sub of f.submissions) await s.submission_history.put(sub);
  }
  if (!(await s.availability.get("default")))
    await s.availability.put({ id: "default", weekly_defaults: [0, 1, 2, 3, 4, 5, 6].map((day) => ({ day, minutes: 240 })), busy_blocks: [] });
  for (const [i, minutes] of [50, 35, 20].entries())
    await s.study_session.put({ session_id: `preview-${i}`, course_id: 1, module_id: 103 + i, started_at: ago(i + 1), ended_at: ago(i + 1), active_minutes: minutes });

  const wide = new URLSearchParams(location.search).get("view") === "page";
  document.body.classList.toggle("page", wide);
  createRoot(document.getElementById("root")!).render(
    <App
      wide={wide}
      onOpenInsights={wide ? undefined : () => void window.open("?view=page")}
      availability={await s.availability.get("default")}
      putAvailability={s.availability.put}
      settings={await s.settings.get("default")}
      saveSettings={s.settings.put}
      initial={await s.course_cache.getAll()}
      save={s.course_cache.put}
      submissions={await s.submission_history.getAll()}
      initialSessions={await s.study_session.getAll()}
      putSession={s.study_session.put}
      removeSession={s.study_session.delete}
      overrides={await s.study_override.getAll()}
      putOverride={s.study_override.put}
      removeOverride={s.study_override.delete}
      stressTaps={await s.stress_tap.getAll()}
      putStressTap={s.stress_tap.put}
      firstUse={ago(10).slice(0, 10)}
      planToday={() => planTodayFromStorage(db, null)}
      lastRun={await s.plan_run.get("last")}
      connect={async () => Promise.reject(new Error("The preview has no Google sign-in."))}
      onExport={async () => {}}
    />,
  );
  const tab = new URLSearchParams(location.search).get("tab");
  if (tab) requestAnimationFrame(() => document.getElementById(`tab-${tab}`)?.click());
})();
