import { useEffect, useLayoutEffect, useState, type KeyboardEvent, type MouseEvent } from "react";
import type { LambdaPreset } from "../planner/planDay";
import type { Availability, OwnBlock, PlanRun, Settings, StressTapRecord, StudyOverride } from "../storage/db";
import { tapRecord } from "../planner/stressTap";
import type { Level3 } from "../model/v3/evidence";
import { bundledCptsV3 } from "../model/v3/loadCpts";
import { studySoFarByCourse } from "../planner/studySoFar";
import type { Loaded } from "./open";
import { Tonight } from "./Tonight";
import { LastRun } from "./LastRun";
import { IcsExport } from "./IcsExport";
import { dayBudget, dropToken, SIGNED_OUT, type Hours as CalendarHours } from "../calendar/freebusy";
import type { CourseCache, Submission } from "../canvas/load";
import { Courses } from "./Courses";
import { confirmDueAt } from "../canvas/undated";
import type { StudySession } from "../storage/db";
import { deleteSession, editSession } from "../timer/sessions";
import { Sessions } from "./Sessions";
import { Undated } from "./Undated";
import { Timer } from "./Timer";
import { MyCourses } from "./MyCourses";
import { isTicked, visibleCourses } from "./visibleCourses";
import { Hours } from "./Hours";
import { saveAvailability } from "../planner/availability";
import { applyTheme, courseSlots, type Theme } from "./display";
import { Insights } from "./Insights";

/** The Study so far cut points from the bundled tables; validated once by bundledCptsV3. */
let cuts: ReturnType<typeof bundledCptsV3>["cut_points"]["study_spacing_days_per_week"] | undefined;
const cptsCuts = () => (cuts ??= bundledCptsV3().cut_points.study_spacing_days_per_week);

/** The popup's sections. Every panel stays mounted (a running timer and half-filled forms survive a switch); the stylesheet hides the inactive ones. */
const ALL_TABS = [
  { id: "today", label: "Today" },
  { id: "insights", label: "Insights" }, // full page only: it needs the width
  { id: "timer", label: "Timer" },
  { id: "courses", label: "Courses" },
  { id: "settings", label: "Settings" },
] as const;
type TabId = (typeof ALL_TABS)[number]["id"];
const THEMES: Record<Theme, string> = { system: "System", light: "Light", dark: "Dark" };

export function App({
  initial = [],
  submissions: initialSubmissions = [],
  load,
  availability: initialAvailability = { id: "default", weekly_defaults: [], busy_blocks: [] },
  settings = { id: "default", lambda_preset: "balanced" },
  saveSettings = async () => {},
  putAvailability = async () => {},
  save,
  initialSessions = [],
  putSession = async () => {},
  removeSession = async () => {},
  onExport,
  connect,
  calendarFetch,
  ownBlocks = [],
  planToday,
  lastRun,
  silentConnect,
  forgetToken = dropToken,
  overrides: initialOverrides = [],
  putOverride = async () => {},
  removeOverride = async () => {},
  firstUse = null,
  stressTaps: initialTaps = [],
  putStressTap,
  wide = false,
  onOpenInsights,
}: {
  /** The full-page view (page.html): the same sections in a wide window, plus Insights, which opens first. */
  wide?: boolean;
  /** Opens the full-page view on Insights. Given to the popup only; omit to hide the button. */
  onOpenInsights?: () => void;
  /** Stress taps stored so far (stress_tap store). */
  stressTaps?: StressTapRecord[];
  /** Stores a tap. Omit to hide the stress control. */
  putStressTap?: (t: StressTapRecord) => Promise<unknown>;
  /** Study so far levels the student set by hand, one per course (study_override store). */
  overrides?: StudyOverride[];
  putOverride?: (o: StudyOverride) => Promise<void>;
  removeOverride?: (canvasCourseId: number) => Promise<unknown>;
  /** Local day (YYYY-MM-DD) the timer was first used (timer_meta); the fallback start of a course's counting period. */
  firstUse?: string | null;
  /** Removes a token Google rejected from Chrome's cache (calendar/freebusy dropToken). */
  forgetToken?: (token: string) => Promise<void>;
  /** A token without any prompt (calendar/freebusy silentToken), asked for on open only if the student connected before. */
  silentConnect?: () => Promise<string | null>;
  /** Re-plans today (planner/replan.ts) with the token from Connect, or null to plan without writing. Omit to hide the button. */
  planToday?: (token: string | null) => Promise<PlanRun>;
  /** The last stored plan run (nightly or Plan today). */
  lastRun?: PlanRun;
  /** Study blocks the planner wrote to Google Calendar; free/busy removes them from busy time. */
  ownBlocks?: OwnBlock[];
  /** Starts Google sign-in and returns a token. Omit to hide the Connect button. */
  connect?: () => Promise<string>;
  calendarFetch?: typeof fetch;
  onExport?: () => Promise<void>;
  /** Runs on open: loadCanvas. Cached data shows meanwhile. */
  load?: (progress: (step: string) => void) => Promise<Loaded>;
  availability?: Availability;
  settings?: Settings;
  saveSettings?: (s: Settings) => Promise<void>;
  putAvailability?: (a: Availability) => Promise<void>;
  initial?: CourseCache[];
  submissions?: Submission[];
  save: (c: CourseCache) => Promise<void>;
  initialSessions?: StudySession[];
  putSession?: (s: StudySession) => Promise<void>;
  removeSession?: (id: string) => Promise<unknown>;
}) {
  const [allCourses, setCourses] = useState(initial);
  const [submissions, setSubmissions] = useState(initialSubmissions);
  const [availability, setAvailability] = useState(initialAvailability);
  const [prefs, setPrefs] = useState(settings);
  const [step, setStep] = useState<string | null>(load ? "Loading…" : null);
  const [errors, setErrors] = useState<string[]>([]);
  useEffect(() => {
    if (!load) return;
    load(setStep)
      .then((r) => {
        setCourses(r.courses);
        setSubmissions(r.submissions);
        setErrors(r.errors);
      }, (e) => setErrors([e instanceof Error ? e.message : String(e)]))
      .finally(() => setStep(null));
  }, [load]);
  const [sessions, setSessions] = useState(initialSessions);
  const [failed, setFailed] = useState(false);
  const ok = () => setFailed(false);
  const fail = () => setFailed(true);
  const [cal, setCal] = useState<CalendarHours | undefined>();
  const [token, setToken] = useState<string | null>(null);
  const [run, setRun] = useState(lastRun);
  const [planning, setPlanning] = useState(false);
  const [planError, setPlanError] = useState<string | null>(null);
  // A student who clicked Connect in an earlier popup: Chrome is asked for the token without a prompt (silentToken).
  // Never asked at all for a student who never connected.
  const [signedOut, setSignedOut] = useState(false);
  /** Today's budget with token `t`; a token Google rejects is dropped from Chrome and Connect is offered again. */
  const applyToken = async (t: string, a: Availability) => {
    // Only blocks that have not started are cut out of busy time, as in Plan today: a started block stays busy, so the budget H here is Plan today's.
    const now = new Date();
    const h = await dayBudget(t, a, "today", now, ownBlocks.filter((b) => Date.parse(b.start) >= now.getTime()), calendarFetch);
    if (h.expired) await forgetToken(t);
    setToken(h.expired ? null : t);
    setSignedOut(!!h.expired);
    setCal(h);
  };
  useEffect(() => {
    if (!silentConnect || !settings.calendar_connected) return;
    void silentConnect().then((t) => (t ? applyToken(t, initialAvailability) : undefined));
  }, []); // once, on open: the props are the popup's opening state
  const connectCal = async () => {
    try {
      const t = await connect!();
      if (!prefs.calendar_connected) savePrefs({ ...prefs, calendar_connected: true });
      await applyToken(t, availability);
    } catch {
      setCal({ ...(await dayBudget(null, availability, "today", new Date())), note: "Could not sign in to Google Calendar; using your manual hours." });
    }
  };
  const runPlanToday = () => {
    setPlanning(true);
    setPlanError(null);
    planToday!(token)
      .then((r) => {
        setRun(r);
        // replanDay already dropped a token Google rejected; offer Connect again.
        if (r.message.includes(SIGNED_OUT)) {
          setToken(null);
          setSignedOut(true);
        }
      }, (e) => setPlanError(`Could not plan today: ${e instanceof Error ? e.message : String(e)}`))
      .finally(() => setPlanning(false));
  };
  const [overrides, setOverrides] = useState(initialOverrides);
  const courses = visibleCourses(allCourses, prefs, new Date());
  // Same function as the nightly worker and Plan today (planner/studySoFar.ts), over the popup's live copy of storage.
  const studyEvidence = studySoFarByCourse({
    courses, sessions, overrides, firstUse, now: new Date(), cuts: cptsCuts(),
  });
  const setStudyLevel = (id: number, level: Level3 | null) => {
    const rest = (os: StudyOverride[]) => os.filter((o) => o.canvas_course_id !== id);
    const next: StudyOverride | null = level && { canvas_course_id: id, level, set_at: new Date().toISOString() };
    (next ? putOverride(next) : removeOverride(id))
      .then(() => setOverrides((os) => (next ? [...rest(os), next] : rest(os))))
      .then(ok, fail);
  };
  const [taps, setTaps] = useState(initialTaps);
  const tapStress = (level: Level3) => {
    const next = tapRecord(level, new Date());
    putStressTap!(next)
      .then(() => setTaps((ts) => [...ts.filter((t) => t.day !== next.day), next]))
      .then(ok, fail);
  };
  /** A finished timer session is saved, then counted in the next plan. */
  const addSession = (s: StudySession) =>
    putSession(s).then(() => setSessions((ss) => [...ss.filter((x) => x.session_id !== s.session_id), s]));
  const savePrefs = (next: Settings) => {
    setPrefs(next);
    saveSettings(next).then(ok, fail);
  };
  // Before the first paint, so a forced theme never flashes the other one.
  useLayoutEffect(() => applyTheme(prefs.theme), [prefs.theme]);
  const TABS = ALL_TABS.filter((t) => wide || t.id !== "insights");
  const [tab, setTab] = useState<TabId>(wide ? "insights" : "today");
  const now = new Date();
  const live = {
    courses, submissions, availability, preset: prefs.lambda_preset, targets: prefs.targets ?? {}, now,
    calendarHours: cal?.hours, hoursSource: cal?.source, ownBlocks, studyEvidence, taps,
  };
  const [timing, setTiming] = useState(false);
  /** Left and right arrows move between tabs, as in any tab list. */
  const onTabKey = (e: KeyboardEvent) => {
    const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!step) return;
    const next = TABS[(TABS.findIndex((t) => t.id === tab) + step + TABS.length) % TABS.length].id;
    setTab(next);
    document.getElementById(`tab-${next}`)?.focus();
  };
  /** An in-page link ("Set your study hours") opens the section its target is in, then scrolls to it. */
  const followLink = (e: MouseEvent) => {
    const href = (e.target as Element).closest?.("a")?.getAttribute("href");
    const target = href?.startsWith("#") ? document.getElementById(href.slice(1)) : null;
    const panel = target?.closest<HTMLElement>("[data-panel]")?.dataset.panel as TabId | undefined;
    if (!target || !panel) return;
    e.preventDefault();
    setTab(panel);
    requestAnimationFrame(() => target.scrollIntoView?.({ block: "start" }));
  };
  const slots = courseSlots(allCourses);
  const panel = (id: TabId) => ({
    role: "tabpanel", id: `panel-${id}`, "aria-labelledby": `tab-${id}`, className: "panel", "data-panel": id, "data-active": tab === id,
  });
  return (
    <div className={wide ? "app wide" : "app"} onClick={followLink}>
      <header className="top">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true"><i /><i /><i /></span>
          <h1>Bayesian Study Planner</h1>
        </div>
        <div className="tabs" role="tablist" aria-label="Sections" onKeyDown={onTabKey}>
          {TABS.map((t) => (
            <button key={t.id} role="tab" id={`tab-${t.id}`} aria-selected={tab === t.id} aria-controls={`panel-${t.id}`} tabIndex={tab === t.id ? 0 : -1} onClick={() => setTab(t.id)}>
              {t.label}
              {t.id === "timer" && timing && (
                <>
                  <span className="tab-dot" aria-hidden="true" />
                  <span className="sr-only">, running</span>
                </>
              )}
            </button>
          ))}
          {onOpenInsights && <button className="tab-link" onClick={onOpenInsights} title="Charts of today's plan, in a full tab">Insights</button>}
        </div>
      </header>
      <div className="notices">
        {failed && <p role="alert">Could not save the change.</p>}
        {step && <p role="status" className="status">{step}</p>}
        {errors.map((m) => <p role="alert" key={m}>{m}</p>)}
      </div>
      <div className="panels">
        <div {...panel("today")}>
          {connect && (!cal || signedOut) && (
            <section className="connect">
              <p className="hint">Plan around your calendar. Only free and busy times are read.</p>
              <button onClick={connectCal}>Connect Google Calendar</button>
            </section>
          )}
          {cal?.note && <p role="note">{cal.note}</p>}
          <Tonight
            calendarHours={cal?.hours}
            hoursSource={cal?.source}
            windowClosed={cal?.closed}
            ownBlocks={ownBlocks}
            courses={courses}
            submissions={submissions}
            availability={availability}
            preset={prefs.lambda_preset}
            targets={prefs.targets ?? {}}
            onTarget={(id, t) => savePrefs({ ...prefs, targets: { ...prefs.targets, [id]: t } })}
            onPreset={(p: LambdaPreset) => savePrefs({ ...prefs, lambda_preset: p })}
            onPlanToday={planToday && runPlanToday}
            planning={planning}
            studyEvidence={studyEvidence}
            onStudyLevel={setStudyLevel}
            taps={taps}
            onStressTap={putStressTap && tapStress}
            slots={slots}
          />
          {planError && <p role="alert">{planError}</p>}
          {run && <LastRun run={run} />}
          {run && !token && <IcsExport run={run} availability={availability} />}
        </div>
        {wide && (
          <div {...panel("insights")}>
            <Insights {...live} sessions={sessions} slots={slots} onPreset={(p: LambdaPreset) => savePrefs({ ...prefs, lambda_preset: p })} />
          </div>
        )}
        <div {...panel("timer")}>
          <Timer courses={courses} save={addSession} slots={slots} onRunning={setTiming} />
          <Sessions
            courses={courses}
            sessions={sessions}
            slots={slots}
            onEdit={(id, change) => {
              const next = editSession(sessions, id, change);
              return putSession(next.find((s) => s.session_id === id)!).then(() => {
                ok();
                setSessions(next);
              }, fail);
            }}
            onDelete={(id) =>
              removeSession(id).then(() => {
                ok();
                setSessions(deleteSession(sessions, id));
              }, fail)
            }
          />
        </div>
        <div {...panel("courses")}>
          {!allCourses.length && !step && (
            <p className="empty">No courses loaded yet. Sign in to Canvas at canvas.ubc.ca in this browser, then open the planner again.</p>
          )}
          <MyCourses
            courses={allCourses}
            slots={slots}
            isTicked={(c) => isTicked(c, prefs, new Date())}
            onToggle={(id, t) => savePrefs({ ...prefs, ticked: { ...prefs.ticked, [id]: t } })}
          />
          <Undated
            courses={courses}
            submissions={submissions}
            onSet={(c, i, d) =>
              confirmDueAt(allCourses, c, i, d, save).then((next) => {
                ok();
                setCourses(next);
              }, fail)
            }
          />
          <Courses
            courses={courses}
            submissions={submissions}
            onChange={(c) =>
              save(c).then(() => {
                ok();
                setCourses(allCourses.map((x) => (x.canvas_course_id === c.canvas_course_id ? c : x)));
              }, fail)
            }
          />
        </div>
        <div {...panel("settings")}>
          <Hours availability={availability} onSave={(a) => saveAvailability(putAvailability, a).then(() => setAvailability(a))} />
          <section>
            <h2>Appearance</h2>
            <fieldset className="field">
              <legend>Theme</legend>
              <div className="seg">
                {(Object.keys(THEMES) as Theme[]).map((t) => (
                  <label key={t}>
                    <input type="radio" name="theme" value={t} checked={(prefs.theme ?? "system") === t} onChange={() => savePrefs({ ...prefs, theme: t })} />
                    {THEMES[t]}
                  </label>
                ))}
              </div>
              <p className="hint">System follows your device&apos;s light or dark setting.</p>
            </fieldset>
          </section>
          {onExport && (
            <section>
              <h2>Your data</h2>
              <p className="hint">Everything the planner stores stays on this device. Export saves a copy as a JSON file.</p>
              <p className="row-gap"><button onClick={() => onExport().then(ok, fail)}>Export my data</button></p>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
