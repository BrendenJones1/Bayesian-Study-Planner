import { useState } from "react";
import { DEFAULTS } from "../planner/availability";
import type { Availability } from "../storage/db";

const clock = (min: number) => `${String(Math.floor(min / 60)).padStart(2, "0")}:${String(min % 60).padStart(2, "0")}`;
const minutes = (hhmm: string) => {
  const [h, m] = hhmm.split(":").map(Number);
  return h * 60 + m;
};
const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

/** "Study hours" form: hours free on each weekday (weekly_defaults, in minutes), the study window and the daily maximum. */
export function Hours({ availability, onSave }: { availability: Availability; onSave: (a: Availability) => Promise<void> }) {
  const [vals, setVals] = useState(() =>
    DAYS.map((_, d) => {
      const m = availability.weekly_defaults.find((x) => x.day === d)?.minutes;
      return m === undefined ? "" : String(m / 60);
    }),
  );
  const [win, setWin] = useState([availability.window_start ?? DEFAULTS.window_start, availability.window_end ?? DEFAULTS.window_end].map(clock));
  const [cap, setCap] = useState(String(availability.max_hours ?? DEFAULTS.max_hours));
  const [error, setError] = useState<string | null>(null);
  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const hours = vals.map((v) => (v.trim() === "" ? 0 : Number(v)));
    if (hours.some((h) => !(h >= 0 && h <= 24))) return setError("Hours must be between 0 and 24.");
    if (win.some((w) => !/^\d\d:\d\d$/.test(w)) || !(Number(cap) > 0)) return setError("Enter a study window and a daily maximum.");
    setError(null);
    onSave({ ...availability, window_start: minutes(win[0]), window_end: minutes(win[1]), max_hours: Number(cap), weekly_defaults: hours.map((h, day) => ({ day, minutes: Math.round(h * 60) })) }).catch((err) =>
      setError(err instanceof Error ? err.message : String(err)),
    );
  };
  return (
    <form id="study-hours" onSubmit={submit}>
      <h2>Study hours</h2>
      {DAYS.map((name, d) => (
        <label key={name}>
          {name}{" "}
          <input type="number" step="any" aria-label={name} value={vals[d]} onChange={(e) => setVals(vals.map((v, i) => (i === d ? e.target.value : v)))} />
        </label>
      ))}
      <label>
        Study window starts{" "}
        <input type="time" aria-label="Study window start" value={win[0]} onChange={(e) => setWin([e.target.value, win[1]])} />
      </label>
      <label>
        Study window ends{" "}
        <input type="time" aria-label="Study window end" value={win[1]} onChange={(e) => setWin([win[0], e.target.value])} />
      </label>
      <label>
        Daily maximum (hours){" "}
        <input type="number" step="any" aria-label="Daily maximum" value={cap} onChange={(e) => setCap(e.target.value)} />
      </label>
      {error && <p role="alert">{error}</p>}
      <button type="submit">Save hours</button>
    </form>
  );
}
