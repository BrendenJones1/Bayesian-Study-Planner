import { LEVELS3 } from "../model/v3/constants";
import type { Level3 } from "../model/v3/evidence";
import type { StudySoFarEvidence } from "../model/v3/studySoFar";

const SOURCE: Record<StudySoFarEvidence["source"], string> = {
  override: "set by you",
  timer: "from the timer",
  inferred: "inferred from graded work",
};

/**
 * Study so far for one course: the level the plan uses and where it came from, in text, with buttons to set low, med
 * or high by hand and to clear it (docs/design-v3.md, "Study so far evidence order"). The numbers come from
 * model/v3/studySoFar.ts; this only shows them.
 */
export function StudySoFar({
  code,
  evidence,
  onSet,
}: {
  code: string;
  evidence: StudySoFarEvidence;
  /** null clears the hand-set level. */
  onSet: (level: Level3 | null) => void;
}) {
  const { level, source, detail } = evidence;
  return (
    <fieldset className="field">
      {/* The course code is part of the group's name for a screen reader; on screen the block's heading already gives it. */}
      <legend>Study so far<span className="sr-only">, {code}</span></legend>
      <p className="field-control">
        <span className="seg">
          {LEVELS3.map((l) => (
            <button
              key={l}
              aria-label={`Set Study so far for ${code} to ${l}`}
              aria-pressed={source === "override" && level === l}
              onClick={() => onSet(l)}
            >
              {l}
            </button>
          ))}
        </span>
        <button className="quiet" aria-label={`Clear the Study so far level you set for ${code}`} disabled={source !== "override"} onClick={() => onSet(null)}>
          Clear
        </button>
      </p>
      <div className="hint run">
        <p>
          Level in use: {level ?? "none, left for the model to infer"}. Source: {SOURCE[source]}.
        </p>
        <p>{detail}</p>
        <p>Any chance shown below is for students like you at this level of study so far.</p>
      </div>
    </fieldset>
  );
}
