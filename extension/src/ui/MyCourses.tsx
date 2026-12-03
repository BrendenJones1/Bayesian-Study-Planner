import type { CourseCache } from "../canvas/load";
import { courseStyle } from "./display";

export function MyCourses({
  courses,
  isTicked,
  onToggle,
  slots = {},
}: {
  /** The colour slot of each course by canvas_course_id (ui/display.ts courseSlots). */
  slots?: Record<number, number>;
  courses: CourseCache[];
  isTicked: (c: CourseCache) => boolean;
  onToggle: (id: number, ticked: boolean) => void;
}) {
  if (courses.length === 0) return null;
  return (
    <section>
      <h2>My courses</h2>
      <p className="hint">Ticked courses are planned and shown in every section.</p>
      <div className="checks">
        {courses.map((c) => (
          <label key={c.canvas_course_id} className="check">
            <input type="checkbox" checked={isTicked(c)} onChange={(e) => onToggle(c.canvas_course_id, e.target.checked)} />
            <span className="swatch" style={courseStyle(slots[c.canvas_course_id])} />
            {c.course_code}
          </label>
        ))}
      </div>
    </section>
  );
}
