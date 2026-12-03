import { localDay } from "../model/shared";
import { PCT_BINS, PCT_EDGES } from "../model/v3/constants";
import { spacingByDay } from "../model/v3/studySoFar";
import { dayInsights, type CourseInsight, type DayInsights, type TradePoint } from "../planner/insights";
import type { LambdaPreset } from "../planner/planDay";
import type { StudySession } from "../storage/db";
import { courseSlots, courseStyle, inHundred, shortCode } from "./display";
import { cptsV3, liveDay, type LiveDayInput } from "./liveDay";
import { PRESETS, Priority } from "./Tonight";

/** The UBC letter grade of each final-grade bin, in PCT_BINS order (the bins' edges are the UBC letter boundaries). */
export const LETTERS = ["F", "D", "C-", "C", "C+", "B-", "B", "B+", "A-", "A", "A+"] as const;
const DAY = 86_400_000;
const RHYTHM_DAYS = 28;
const n4 = (x: number) => x.toFixed(4);
const per100 = (x: number) => `${x >= 0 ? "+" : "−"}${Math.abs(x * 100).toFixed(1)}`;

/**
 * One course's final-grade distribution at the planned hours: one bar per letter grade, the bars at or above the
 * target solid, the target as a dashed line. `max` is the tallest bar of any course, so the charts share a scale.
 */
export function GradeBars({ dist, target, max, label }: { dist: number[]; target: number; max: number; label: string }) {
  const W = 264, H = 104, base = H - 18, gap = 3, bw = (W - gap * (dist.length - 1)) / dist.length;
  const from = PCT_EDGES.indexOf(target as (typeof PCT_EDGES)[number]); // the first bin at or above the target
  return (
    <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={label}>
      {dist.map((v, i) => {
        const h = Math.max(2, (v / max) * base), x = i * (bw + gap), r = Math.min(3, h / 2);
        return (
          <g key={i}>
            <path className="bar" data-at-target={from >= 0 && i >= from} d={`M${x},${base}V${base - h + r}a${r},${r} 0 0 1 ${r},${-r}h${bw - 2 * r}a${r},${r} 0 0 1 ${r},${r}V${base}Z`}>
              <title>{`${LETTERS[i]} (${PCT_BINS[i]}%): ${inHundred(v)} in 100`}</title>
            </path>
            {i % 2 === 0 && <text className="tick" x={x + bw / 2} y={H - 4} textAnchor="middle">{LETTERS[i]}</text>}
          </g>
        );
      })}
      {from > 0 && <line className="target" x1={from * (bw + gap) - gap / 2} x2={from * (bw + gap) - gap / 2} y1={0} y2={base} />}
    </svg>
  );
}

/** Evenly spread directions for n courses around today, flat rather than tall for two or fewer. */
const angles = (n: number) => (n <= 2 ? [180, 0].slice(0, n) : Array.from({ length: n }, (_, k) => 180 + ((k + 0.5) * 360) / n));

/**
 * The course map: today in the middle, each planned course around it with its exam on the way, and the course's
 * modules fanned out behind it. A module on the exam is drawn by the mastery level the network was given (high filled,
 * med half-toned, low a ring) or as predicted when it was given none; a module not on the exam is a small grey dot.
 * The same facts are listed in text after the drawing.
 */
export function CourseMap({ courses, slots }: { courses: CourseInsight[]; slots: Record<number, number> }) {
  const W = 520, H = 400, cx = W / 2, cy = H / 2, RX = W * 0.3, RY = H * 0.27;
  const rad = (deg: number) => (deg * Math.PI) / 180;
  const dirs = angles(courses.length);
  return (
    <>
      <svg className="chart map" viewBox={`0 0 ${W} ${H}`} aria-hidden="true">
        {courses.map((c, k) => {
          const a = rad(dirs[k]), x = cx + Math.cos(a) * RX, y = cy + Math.sin(a) * RY;
          const ex = cx + (x - cx) * 0.52, ey = cy + (y - cy) * 0.52;
          const m = c.modules.length, step = m > 1 ? Math.min(30, 200 / (m - 1)) : 0;
          const below = y < cy; // the course label goes on the side facing the middle, away from the fan
          const left = x < cx;
          const used = c.plan.query !== null; // a settled or unplanned course gave the network no module evidence
          return (
            <g key={c.plan.course.canvas_course_id} style={courseStyle(slots[c.plan.course.canvas_course_id])}>
              <line className="trunk" x1={cx} y1={cy} x2={x} y2={y} />
              {c.modules.map((mod, i) => {
                const t = rad(dirs[k] + (i - (m - 1) / 2) * step), R = m > 7 && i % 2 ? 58 : 78;
                const mx = x + Math.cos(t) * R, my = y + Math.sin(t) * R;
                const state = !mod.covered || !used ? "off" : (mod.mastery ?? "predicted");
                return (
                  <g key={mod.id}>
                    <line className="leaf" data-state={state} x1={x} y1={y} x2={mx} y2={my} />
                    <circle className="module" data-state={state} cx={mx} cy={my} r={state === "off" ? 3 : 6}>
                      <title>{`${mod.name}: ${!mod.covered ? "not on this exam" : !used ? "not used, the course is not queried today" : mod.mastery ? `mastery ${mod.mastery}` : "mastery predicted"}`}</title>
                    </circle>
                  </g>
                );
              })}
              <rect className="exam" x={ex - 6} y={ey - 6} width={12} height={12} rx={2} transform={`rotate(45 ${ex} ${ey})`} />
              {/* The exam's label sits beside its mark on the outer side; the course's label hangs off the node, clear of the fan. */}
              <text className="halo" x={ex + (left ? -12 : 12)} y={ey + 4} textAnchor={left ? "end" : "start"}>in {c.plan.daysToExam} {c.plan.daysToExam === 1 ? "day" : "days"}</text>
              <circle className="course-node" cx={x} cy={y} r={13} />
              <text className="halo name" x={x + (left ? 8 : -8)} y={y + (below ? 30 : -21)} textAnchor={left ? "end" : "start"}>{shortCode(c.plan.course.course_code)}</text>
            </g>
          );
        })}
        <circle className="today" cx={cx} cy={cy} r={8} />
        <text className="halo name" x={cx} y={cy + 25} textAnchor="middle">Today</text>
      </svg>
      <ul className="sr-only" aria-label="Course map in words">
        {courses.map((c) => {
          const on = c.modules.filter((m) => m.covered);
          const count = (l: string | null) => on.filter((m) => m.mastery === l).length;
          return (
            <li key={c.plan.course.canvas_course_id}>
              {c.plan.course.course_code}: {c.plan.exam.name} in {c.plan.daysToExam} {c.plan.daysToExam === 1 ? "day" : "days"}. {on.length} of {c.modules.length} modules are on it
              {c.plan.query ? `: ${count("high")} with mastery high, ${count("med")} med, ${count("low")} low, ${count(null)} predicted.` : "; the course is not queried today, so their mastery is not used."}
            </li>
          );
        })}
      </ul>
      <p className="key">
        <span><i data-state="high" />high</span>
        <span><i data-state="med" />med</span>
        <span><i data-state="low" />low</span>
        <span><i data-state="predicted" />predicted</span>
        <span><i data-state="off" />not on the exam, or not used</span>
        <span><i data-state="exam" />exam</span>
      </p>
    </>
  );
}

/**
 * The trade-off: each point is the best plan for some total of hours today (planner/insights.ts), placed by expected
 * stress tomorrow and the mean chance over the planned courses. The three priorities are marked; the one in use is
 * filled. Points past today's budget are faint.
 */
export function TradeChart({ curve, presets, preset }: Pick<DayInsights, "curve" | "presets"> & { preset: LambdaPreset }) {
  const W = 380, H = 214, L = 40, R = 16, T = 18, B = 30;
  const all = [...curve, ...presets.map((p) => p.point)];
  const span = (vs: number[]) => {
    const lo = Math.min(...vs), hi = Math.max(...vs), pad = (hi - lo || 0.02) * 0.12;
    return [lo - pad, hi + pad] as const;
  };
  const [x0, x1] = span(all.map((p) => p.eStress)), [y0, y1] = span(all.map((p) => p.meanChance));
  const x = (v: number) => L + ((v - x0) / (x1 - x0)) * (W - L - R), y = (v: number) => T + (1 - (v - y0) / (y1 - y0)) * (H - T - B);
  const ticks = [0.1, 0.5, 0.9].map((f) => y0 + f * (y1 - y0));
  // Priorities that pick the same plan share one mark and one label.
  const marks = new Map<number, { point: TradePoint; presets: LambdaPreset[] }>();
  for (const p of presets) marks.set(p.point.hours, { point: p.point, presets: [...(marks.get(p.point.hours)?.presets ?? []), p.preset] });
  const tip = (p: TradePoint) => `${p.hours} h today: E[stress next] ${n4(p.eStress)}, mean chance ${n4(p.meanChance)}${p.overBudget ? " (over today's budget)" : ""}`;
  return (
    <svg className="chart trade" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Mean chance of reaching the targets against expected stress tomorrow, for each total of hours today">
      {ticks.map((t) => (
        <g key={t}>
          <line className="grid" x1={L} x2={W - R} y1={y(t)} y2={y(t)} />
          <text className="tick" x={L - 7} y={y(t) + 4} textAnchor="end">{Math.round(t * 100)}</text>
        </g>
      ))}
      <text className="tick" x={L - 7} y={9} textAnchor="end">in 100</text>
      <polyline className="curve" points={curve.map((p) => `${x(p.eStress).toFixed(1)},${y(p.meanChance).toFixed(1)}`).join(" ")} />
      {curve.map((p) => (
        <circle key={p.hours} className="pt" data-over={p.overBudget} cx={x(p.eStress)} cy={y(p.meanChance)} r={3}><title>{tip(p)}</title></circle>
      ))}
      {[...marks.values()].map((m, i) => {
        const px = x(m.point.eStress), py = y(m.point.meanChance), on = m.presets.includes(preset), right = px > W * 0.55;
        const who = m.presets.length === presets.length ? "All three priorities" : m.presets.map((k) => PRESETS[k]).join(" and ");
        return (
          <g key={m.point.hours}>
            <circle className="mark" data-on={on} cx={px} cy={py} r={5.5}><title>{tip(m.point)}</title></circle>
            <text className={on ? "halo name" : "halo"} x={px + (right ? 2 : 9)} y={py + (i % 2 && !right ? -11 : 19)} textAnchor={right ? "end" : "start"}>
              {who}, {m.point.hours} h
            </text>
          </g>
        );
      })}
      <text className="tick" x={L} y={H - 6}>calmer</text>
      <text className="tick" x={W - R} y={H - 6} textAnchor="end">more expected stress tomorrow</text>
    </svg>
  );
}

/** The last four weeks of timer days for one course: a cell per local day, shaded by that day's share of the spacing count. */
function Rhythm({ sessions, now }: { sessions: StudySession[]; now: Date }) {
  const days = Array.from({ length: RHYTHM_DAYS }, (_, i) => localDay(new Date(now.getTime() - (RHYTHM_DAYS - 1 - i) * DAY).toISOString()));
  const by = spacingByDay(sessions, days[0], now);
  return (
    <span className="rhythm-cells">
      {days.map((d) => <i key={d} title={`${d}: ${by.has(d) ? `${Math.round(by.get(d)! * 100)}% of a full day` : "no session"}`} style={by.has(d) ? { opacity: 0.35 + 0.65 * by.get(d)! } : undefined} data-on={by.has(d)} />)}
    </span>
  );
}

/**
 * The Insights view (full page only): more of what the day's plan already holds. Grade distributions at the planned
 * hours, the course map, the chance and stress trade-off across hours, what each planned hour adds, and the timer's
 * study rhythm. All numbers come from planner/insights.ts over the same plan the Today view shows.
 */
export function Insights({ sessions = [], slots, onPreset, ...live }: LiveDayInput & { sessions?: StudySession[]; slots?: Record<number, number>; onPreset: (p: LambdaPreset) => void }) {
  let ins: DayInsights;
  let day: ReturnType<typeof liveDay>["day"];
  try {
    ({ day } = liveDay(live));
    ins = dayInsights(cptsV3(), day, live.preset);
  } catch (e) {
    return <section><h2>Insights</h2><p role="alert">Could not work out today&apos;s plan: {e instanceof Error ? e.message : String(e)}</p></section>;
  }
  if (!ins.courses.length)
    return (
      <section>
        <h2>Insights</h2>
        <p className="empty">Nothing to plan today. The planner covers courses with an exam 1 to 14 days away; you can add or confirm exam dates under Courses.</p>
      </section>
    );
  const color = slots ?? courseSlots(live.courses);
  const withDist = ins.courses.filter((c) => c.dist);
  const max = Math.max(0.25, ...withDist.flatMap((c) => c.dist!));
  const top = Math.max(...ins.steps.map((s) => s.gain), 0.0001);
  const furthest = Math.max(...ins.courses.map((c) => c.plan.daysToExam));
  return (
    <section className="insights" aria-label="Insights">
      <div className="in-title">
        <div>
          <h2>Today&apos;s plan in detail</h2>
          <p className="hint">
            {ins.courses.length} {ins.courses.length === 1 ? "exam" : "exams"} in the next {furthest} {furthest === 1 ? "day" : "days"}. Every figure is for students like you in the model&apos;s tables, at the hours planned for today.
          </p>
        </div>
        <Priority preset={live.preset} onPreset={onPreset} name="preset-insights" />
      </div>

      <div className="in-land">
        {ins.courses.map((c) => {
          const { course, target, hours, bound, notes } = c.plan;
          return (
            <div key={course.canvas_course_id} className="in-course" style={courseStyle(color[course.canvas_course_id])}>
              <h3><span className="swatch" />{shortCode(course.course_code)}</h3>
              {c.dist ? (
                <>
                  <p className="in-count"><strong>{inHundred(c.atTarget!).replace("about ", "")}</strong> in 100 have a final of {target}% or more, with {hours}&nbsp;h today</p>
                  <GradeBars dist={c.dist} target={target} max={max} label={`Final grade of students like you in ${course.course_code} with ${hours} h today, by letter grade`} />
                </>
              ) : (
                <p className="hint">{bound ? `Settled before any inference (${bound.reason}). ` : "Not planned. "}{notes[0]}</p>
              )}
            </div>
          );
        })}
      </div>
      {withDist.length > 0 && (
        <details className="numbers">
          <summary>The numbers behind the bars</summary>
          <table className="eu">
            <caption>Share of students like you in each final-grade bin, at the hours planned for today</caption>
            <thead>
              <tr><th scope="col">Course</th>{LETTERS.map((l, i) => <th key={l} scope="col" title={`${PCT_BINS[i]}%`}>{l}</th>)}</tr>
            </thead>
            <tbody>
              {withDist.map((c) => (
                <tr key={c.plan.course.canvas_course_id}><th scope="row">{shortCode(c.plan.course.course_code)}, {c.plan.hours} h</th>{c.dist!.map((v, i) => <td key={i}>{n4(v)}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </details>
      )}

      <div className="in-cols">
        <section>
          <header><h3>Course map</h3><span className="hint">the modules each exam covers</span></header>
          <CourseMap courses={ins.courses} slots={color} />
        </section>
        <section>
          <header><h3>Chance against stress</h3><span className="hint">by total hours today</span></header>
          {ins.curve.length ? (
            <>
              <TradeChart curve={ins.curve} presets={ins.presets} preset={live.preset} />
              <p className="hint">
                Each point is the plan with the highest chance for that many hours, averaged over your courses. The three priorities pick a point within today&apos;s {day.H} h; fainter points are over that budget.
              </p>
            </>
          ) : (
            <p className="hint">No course has a table today, so there is no curve.</p>
          )}
        </section>
        <section>
          <header><h3>What each planned hour adds</h3><span className="hint">per 100</span></header>
          {ins.steps.length ? (
            <ol className="steps">
              {ins.steps.map((s) => (
                <li key={`${s.courseId}:${s.hour}`} style={courseStyle(color[s.courseId])}>
                  <span className="step-course"><span className="swatch" />{shortCode(s.code)}</span>
                  <span className="hint">hour {s.hour}</span>
                  <span className="step-bar"><i style={{ width: `${Math.max(2, (s.gain / top) * 100)}%` }} /></span>
                  <strong>{per100(s.gain)}</strong>
                </li>
              ))}
            </ol>
          ) : (
            <p className="hint">No new hours are planned today.</p>
          )}
          <p className="hint">
            {ins.next
              ? `Gains are per 100 students like you. One more hour would add at most ${per100(ins.next.gain)} (${shortCode(ins.next.code)}) and ${per100(ins.next.stressCost)} to the stress term, λ × E[stress next], on the same scale.`
              : ins.steps.length ? "Gains are per 100 students like you. Today's budget is used up, or no course can take another hour." : ""}
            {ins.steps.length > 0 && " The order shown is largest gain first; the plan itself is chosen as a whole."}
          </p>

          <header className="in-gap"><h3>Study rhythm</h3><span className="hint">timer days, last four weeks</span></header>
          <div className="rhythm">
            {ins.courses.map((c) => {
              const id = c.plan.course.canvas_course_id, ev = live.studyEvidence?.[id];
              return (
                <div key={id} className="rhythm-row" style={courseStyle(color[id])}>
                  <span>{shortCode(c.plan.course.course_code)}</span>
                  <Rhythm sessions={sessions.filter((s) => s.course_id === id)} now={live.now} />
                  <span className="hint">{ev?.level ?? "inferred"}</span>
                </div>
              );
            })}
          </div>
          <p className="hint">A day with 30 minutes or more counts in full. The level on the right is the Study so far the plan uses.</p>
        </section>
      </div>
    </section>
  );
}
