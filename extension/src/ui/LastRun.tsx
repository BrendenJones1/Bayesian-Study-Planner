import type { PlanRun } from "../storage/db";
import { EuTable } from "./Tonight";

const SOURCE = { "free/busy": "Google Calendar free/busy", manual: "your manual hours" } as const;

/** The last stored re-plan (planner/replan.ts): when it ran, for which day, the plan, its EU tables and what was written. */
export function LastRun({ run }: { run: PlanRun }) {
  const planned = run.courses.filter((c) => c.rows);
  const studied = planned.reduce((a, c) => a + (c.done ?? 0), 0); // older runs have no `done`: nothing was studied
  return (
    <section aria-label="Last plan">
      <h2>Last plan</h2>
      <div className="run-meta">
      <p className="hint">
        Worked out {new Date(run.ran_at).toLocaleString()} for {run.day}
        {run.date && ` (${run.date})`}.
      </p>
      {run.total !== null && (
        <p className="hint">
          Plan: {planned.map((c) => `${c.code} ${c.hours} h`).join(", ")}. Total {run.total} h{studied > 0 && ` (${studied} h already studied, ${run.total - studied} h new)`}, plan EU {run.eu!.toFixed(4)}.
          Budget H = {run.H} h, {run.window_closed ? "because the study window is closed" : `from ${SOURCE[run.source]}`}.
        </p>
      )}
      {/* The message carries the written counts (or why nothing was written), so they are shown once. */}
      <p role="status" className="status">{run.message}</p>
      {run.errors.map((e) => <p role="alert" key={e}>{e}</p>)}
      </div>
      {planned.length > 0 && (
        <details>
          <summary>EU table of this plan</summary>
          {planned.map((c) => (
            <EuTable key={c.code} c={{ code: c.code, target: c.target, hours: c.hours, done: c.done, rows: c.rows! }} H={run.H} day={run.day} />
          ))}
        </details>
      )}
    </section>
  );
}
