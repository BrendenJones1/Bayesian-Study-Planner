import type { PlanRun } from "../storage/db";
import { EuTable } from "./Tonight";

const SOURCE = { "free/busy": "Google Calendar free/busy", manual: "your manual hours" } as const;

/** The last stored re-plan (planner/replan.ts): when it ran, for which day, the plan, its EU tables and what was written. */
export function LastRun({ run }: { run: PlanRun }) {
  const planned = run.courses.filter((c) => c.rows);
  return (
    <section aria-label="Last plan">
      <h2>Last plan</h2>
      <p>
        Worked out {new Date(run.ran_at).toLocaleString()} for {run.day}
        {run.date && ` (${run.date})`}.
      </p>
      {run.total !== null && (
        <p>
          Plan: {planned.map((c) => `${c.code} ${c.hours} h`).join(", ")}. Total {run.total} h, plan EU {run.eu!.toFixed(4)}.
          Budget H = {run.H} h, from {SOURCE[run.source]}.
        </p>
      )}
      <p role="status">{run.message}</p>
      {run.written && (
        <p>
          Written to Google Calendar: {run.written.created} created, {run.written.updated} updated, {run.written.removed} removed.
        </p>
      )}
      {run.errors.map((e) => <p role="alert" key={e}>{e}</p>)}
      {planned.length > 0 && (
        <details>
          <summary>EU table of this plan</summary>
          {planned.map((c) => (
            <EuTable key={c.code} c={{ code: c.code, target: c.target, hours: c.hours, rows: c.rows! }} H={run.H} day={run.day} />
          ))}
        </details>
      )}
    </section>
  );
}
