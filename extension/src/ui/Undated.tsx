import { useState } from "react";
import { undatedItems } from "../canvas/undated";
import type { CourseCache, Submission } from "../canvas/load";


/** Lists ungraded exams and major projects with no due date; Confirm hands the chosen day (YYYY-MM-DD) to onSet. */
export function Undated({
  courses,
  submissions = [],
  onSet,
}: {
  courses: CourseCache[];
  submissions?: Submission[];
  onSet: (courseId: number, itemId: string, day: string) => void;
}) {
  const [day, setDay] = useState<Record<string, string>>({});
  const rows = undatedItems(courses, submissions);
  if (!rows.length) return null;
  return (
    <section id="undated">
      <h2>Missing due dates</h2>
      <p className="hint">These have no date in Canvas. An exam is planned only once it has one.</p>
      <ul className="undated">
        {rows.map(({ course, item }) => {
          const key = `${course.canvas_course_id}:${item.item_id}`;
          return (
            <li key={key}>
              <span>{course.course_code}: {item.name}</span>
              <input
                type="date"
                aria-label={`Due date for ${item.name}`}
                value={day[key] ?? ""}
                onChange={(e) => setDay({ ...day, [key]: e.target.value })}
              />
              <button
                disabled={!day[key]}
                onClick={() => onSet(course.canvas_course_id, item.item_id, day[key])}
              >
                Confirm
              </button>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
