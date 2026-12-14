import { useEffect, useState } from "react";
import type { CourseCache } from "../canvas/load";
import type { StudySession } from "../storage/db";
import { clock, courseStyle } from "./display";
import { IDLE_SECONDS, back, idle, resolveIdle, start, stop, type Timer as TimerState } from "../timer/session";

export type IdleApi = {
  setDetectionInterval(seconds: number): void;
  onStateChanged: { addListener(f: (s: string) => void): void; removeListener(f: (s: string) => void): void };
};

/** Sets chrome.idle's threshold to IDLE_SECONDS (Chrome's default is 60 s) and feeds state changes to `set`. Returns cleanup. */
export function listenIdle(
  api: IdleApi,
  set: (f: (c: TimerState | null) => TimerState | null) => void,
  now: () => number,
) {
  api.setDetectionInterval(IDLE_SECONDS);
  const f = (s: string) => set((c) => c && (s === "active" ? back(c, now()) : idle(c, now(), s === "locked")));
  api.onStateChanged.addListener(f);
  return () => api.onStateChanged.removeListener(f);
}

/** Start/stop with a required module; idle pauses and asks on return whether to keep the gap. */
export function Timer({
  courses,
  save,
  idleApi = (globalThis as { chrome?: { idle?: IdleApi } }).chrome?.idle,
  now = Date.now,
  slots = {},
  onRunning,
}: {
  /** The colour slot of each course by canvas_course_id (ui/display.ts courseSlots). */
  slots?: Record<number, number>;
  /** Told whenever a session starts or ends, so the popup can show that the timer is running from any section. */
  onRunning?: (running: boolean) => void;
  courses: CourseCache[];
  save: (s: StudySession) => Promise<void>;
  idleApi?: IdleApi;
  now?: () => number;
}) {
  const [cid, setCid] = useState(0);
  const [mid, setMid] = useState(0);
  const [failed, setFailed] = useState(false);
  const [t, setT] = useState<TimerState | null>(null);
  useEffect(() => (idleApi ? listenIdle(idleApi, setT, now) : undefined), [idleApi, now]);
  const running = t !== null;
  useEffect(() => onRunning?.(running), [running, onRunning]);
  // While a session is counting, the clock is drawn again each second. The time itself always comes from the session.
  const counting = t != null && t.since !== null;
  const [, tick] = useState(0);
  useEffect(() => {
    if (!counting) return;
    const id = setInterval(() => tick((n) => n + 1), 1000);
    return () => clearInterval(id);
  }, [counting]);
  const studied = courses.find((c) => c.canvas_course_id === t?.course_id);
  const what = t && (
    <p className="timer-what">
      <span className="swatch" style={courseStyle(slots[t.course_id])} />
      {studied?.course_code}, {studied?.modules.find((m) => m.id === t.module_id)?.name}
    </p>
  );

  if (t?.returnedAt != null)
    return (
      <section className="timer-live">
        <h2>Study timer</h2>
        {what}
        <p>You were idle for a while. Keep the idle time?</p>
        <p className="button-row">
          <button className="primary" onClick={() => setT(resolveIdle(t, true, now()))}>Keep</button>
          <button onClick={() => setT(resolveIdle(t, false, now()))}>Discard</button>
        </p>
      </section>
    );
  if (t)
    return (
      <section className="timer-live">
        <h2>Study timer</h2>
        <p className="timer-clock" aria-hidden="true">{clock(t.activeMs + (t.since === null ? 0 : now() - t.since))}</p>
        <p>{t.since === null ? "Paused (idle)" : "Studying…"}</p>
        {what}
        {failed && <p role="alert">Could not save the session. Try Stop again.</p>}
        <button
          className="primary wide"
          onClick={() =>
            // Timer keeps running on failure so the session is not lost.
            save(stop(t, now(), crypto.randomUUID())).then(
              () => {
                setFailed(false);
                setT(null);
              },
              () => setFailed(true),
            )
          }
        >
          Stop
        </button>
      </section>
    );
  const course = courses.find((c) => c.canvas_course_id === cid);
  return (
    <section className="timer-form">
      <h2>Study timer</h2>
      <p className="hint">Time you log here counts as Study so far for the course in the next plan.</p>
      <select aria-label="Course" value={cid} onChange={(e) => (setCid(Number(e.target.value)), setMid(0))}>
        <option value={0}>Choose a course</option>
        {courses.map((c) => <option key={c.canvas_course_id} value={c.canvas_course_id}>{c.course_code}</option>)}
      </select>
      {course && (
        <select aria-label="Module" value={mid} onChange={(e) => setMid(Number(e.target.value))}>
          <option value={0}>Choose a module</option>
          {course.modules.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
        </select>
      )}
      <button disabled={!course || !mid} className="primary wide" onClick={() => setT(start(cid, mid, now()))}>
        Start studying
      </button>
    </section>
  );
}
