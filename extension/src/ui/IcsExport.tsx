import { useState } from "react";
import { downloadIcs, planRunToIcs } from "../calendar/ics";
import type { Availability, PlanRun } from "../storage/db";

/**
 * Download of the last plan as an .ics file, for a student who has not connected Google Calendar. Built on the
 * device from the stored run (calendar/ics.ts); nothing is sent anywhere.
 */
export function IcsExport({ run, availability }: { run: PlanRun; availability: Availability }) {
  const [error, setError] = useState<string | null>(null);
  const download = () => {
    try {
      const tz = Intl.DateTimeFormat().resolvedOptions().timeZone; // the study window is in this same local time
      downloadIcs(planRunToIcs(run, availability, tz, new Date()), run.date);
      setError(null);
    } catch (e) {
      setError(`Could not make the .ics file: ${e instanceof Error ? e.message : String(e)}`);
    }
  };
  return (
    <section aria-label="Calendar file">
      <h2>Calendar file</h2>
      <p>
        Google Calendar is not connected. You can download the plan for {run.date} as an .ics file and import it into any
        calendar app. This is a one-time import, not a live sync: the file is not updated when the plan changes, so
        download a new one after planning again. Blocks keep the same ID for the same course and day, so a calendar that
        matches on IDs can replace them instead of adding copies.
      </p>
      <button onClick={download}>Download .ics</button>
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
