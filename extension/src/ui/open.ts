import type { CourseCache, Submission } from "../canvas/load";
import { loadCanvas } from "../canvas/load";
import { createCanvasClient } from "../canvas/client";
import { stores } from "../storage/db";

export interface Loaded {
  courses: CourseCache[];
  submissions: Submission[];
  /** One message per failed step, shown as-is. */
  errors: string[];
}

/** Loads Canvas (GET only) into the course and submission stores; one message per skipped course. A failed course list throws. */
export function loadCanvasToDb(db: IDBDatabase, canvasFetch?: typeof fetch): Promise<string[]> {
  const s = stores(db);
  return loadCanvas(createCanvasClient({ fetchFn: canvasFetch }), {
    putCourse: s.course_cache.put,
    getCourse: async (id) => (await s.course_cache.get(id)) as CourseCache | undefined,
    putSubmission: s.submission_history.put,
  });
}

const msg = (e: unknown) => (e instanceof Error ? e.message : String(e));

/** Popup open: loads Canvas (GET only) and returns what is stored. A failure is reported as a message. The tables are the bundled v3 file, validated once by bundledCptsV3, so nothing else is loaded here. */
export async function loadOnOpen(
  db: IDBDatabase,
  o: { canvasFetch?: typeof fetch },
  progress: (step: string) => void = () => {},
): Promise<Loaded> {
  const s = stores(db);
  const errors: string[] = [];
  progress("Loading Canvas…");
  try {
    errors.push(...(await loadCanvasToDb(db, o.canvasFetch)));
  } catch (e) {
    errors.push(msg(e));
  }
  return {
    courses: await s.course_cache.getAll(),
    submissions: await s.submission_history.getAll(),
    errors,
  };
}
