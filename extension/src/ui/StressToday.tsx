import { LEVELS3 } from "../model/v3/constants";
import type { Level3 } from "../model/v3/evidence";
import type { StressTapRecord } from "../storage/db";

/**
 * Today's stress: low, med or high by hand, with the level in use and its date in text (docs/design-v3.md, Inputs and
 * evidence). A tap is evidence on Stress now only; it never changes a chance of reaching a target (invariant 5e). Stored
 * on this device and never sent anywhere.
 */
export function StressToday({
  today,
  day,
  onTap,
}: {
  /** The tap dated today (the student's local day), if there is one. */
  today?: StressTapRecord;
  /** Today's local date, YYYY-MM-DD. */
  day: string;
  onTap: (level: Level3) => void;
}) {
  return (
    <fieldset className="field">
      <legend>Stress today</legend>
      <p className="seg">
        {LEVELS3.map((l) => (
          <button key={l} aria-label={`Set stress today to ${l}`} aria-pressed={today?.level === l} onClick={() => onTap(l)}>
            {l}
          </button>
        ))}
      </p>
      <div className="hint run">
        <p>
          {today
            ? `Level in use: ${today.level}, tapped on ${today.day}.`
            : `No tap on ${day}, so stress today is inferred from your upcoming deadlines.`}
        </p>
        <p>The tap changes which hours are chosen. The chance shown for each action is for students like you and does not depend on it.</p>
      </div>
    </fieldset>
  );
}
