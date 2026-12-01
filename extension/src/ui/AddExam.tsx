import { useState } from "react";
import type { CourseCache } from "../canvas/load";
import { proposeFromText } from "../canvas/propose";
import { addExam, defaultKind, defaultWeight, deleteExam, kindOf, prefill, type ExamInput, type Kind } from "../canvas/addExam";
import { coverage, isProvisional } from "../canvas/coverage";
import { clearCorrection, correctDate } from "../canvas/examDates";
import { submitExam } from "../canvas/submitExam";

/** "Add exam" form, the exams added by you (edit, delete), and syllabus proposals that open the form pre-filled. */
export function AddExam({ course, onChange }: { course: CourseCache; onChange: (c: CourseCache) => void }) {
  const [editing, setEditing] = useState<string | null>(null);
  const [form, setForm] = useState<Partial<ExamInput>>({});
  const [message, setMessage] = useState("");
  const [fix, setFix] = useState<Record<string, string>>({});
  const title = form.title ?? "";
  const kind = form.kind ?? defaultKind(title);
  const auto = title ? defaultWeight(course, title, kind) : null;
  const probe = form.day ? addExam(course, { title: title || "Exam", day: form.day, kind }, "probe") : null;
  const modules = form.modules ?? (probe ? coverage(probe, "user:probe") : []);
  const proposals = proposeFromText(course);
  const done = (next: CourseCache) => {
    onChange(next);
    setForm({});
    setEditing(null);
  };
  return (
    <section>
      <h3>Add exam</h3>
      <input aria-label="Exam title" value={title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
      <input type="date" aria-label="Exam date" value={form.day ?? ""} onChange={(e) => setForm({ ...form, day: e.target.value })} />
      <select aria-label="Type" value={kind} onChange={(e) => setForm({ ...form, kind: e.target.value as Kind })}>
        <option value="exam">Exam</option>
        <option value="quiz">Quiz</option>
        <option value="project">Project</option>
      </select>
      <fieldset>
        <legend>Covered modules</legend>
        {course.modules.map((m) => (
          <div key={m.id}>
          <label>
            <input
              type="checkbox"
              checked={modules.includes(m.id)}
              onChange={(e) => setForm({ ...form, modules: e.target.checked ? [...modules, m.id] : modules.filter((x) => x !== m.id) })}
            />
            {m.name}
          </label>
          </div>
        ))}
      </fieldset>
      {auto === null && title && (
        <input type="number" aria-label="Weight (%)" value={form.weight ?? ""} onChange={(e) => setForm({ ...form, weight: e.target.value === "" ? null : Number(e.target.value) })} />
      )}
      <button
        disabled={!title || !form.day}
        onClick={() => {
          const input = { title, day: form.day!, modules, weight: form.weight, kind };
          const r = submitExam(course, input, editing);
          if (r.course) done(r.course);
          setMessage(r.message ?? "");
        }}
      >
        {editing ? "Save exam" : "Add exam"}
      </button>
      {message && <p role="alert">{message}</p>}
      {proposals.map((p, k) => (
        <p key={k}>
          Found in {p.source}: “{p.sentence}” (provisional){" "}
          <button onClick={() => setForm(prefill(course, p))}>Use in form</button>
        </p>
      ))}
      <ul>
        {course.items.filter((i) => i.study_candidate || i.added_by_you).map((i) => (
          <li key={i.item_id}>
            {i.name}
            {i.added_by_you && " (added by you)"}
            {isProvisional(course, i.item_id) && " (provisional)"}
            {i.from_event && " (date from Canvas calendar)"}
            {i.due_override && " (date corrected by you)"}
            {!i.added_by_you && (
              <>
                {" "}
                <input
                  type="date"
                  aria-label={`Correct date for ${i.name}`}
                  value={fix[i.item_id] ?? ""}
                  onChange={(e) => setFix({ ...fix, [i.item_id]: e.target.value })}
                />
                <button disabled={!fix[i.item_id]} onClick={() => (onChange(correctDate(course, i.item_id, fix[i.item_id])), setFix({ ...fix, [i.item_id]: "" }))}>
                  Correct date
                </button>
                {i.due_override && <button onClick={() => onChange(clearCorrection(course, i.item_id))}>Clear correction</button>}
              </>
            )}
            {i.added_by_you && (
              <>
                {" "}
                <button onClick={() => (setEditing(i.item_id), setMessage(""), setForm({ title: i.name, day: i.due_at ? new Date(i.due_at).toLocaleDateString("en-CA") : "", modules: i.covered_modules, weight: i.weight_set ? i.weight : undefined, kind: kindOf(i) }))}>Edit</button>
                <button onClick={() => onChange(deleteExam(course, i.item_id))}>Delete</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
