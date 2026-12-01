import { addExam, editExam, type ExamInput } from "./addExam";
import { coverage } from "./coverage";
import { checkExamModules } from "../model/v3/examModules";
import type { CourseCache } from "./load";

/**
 * Adds (or, with `editing`, edits) an exam by hand. Exams need 3 to 8 modules: fewer is rejected with a message
 * (course: null, nothing stored); more than 8 is capped at the 8 most recently released, with a message.
 * Quizzes and projects are not checked.
 */
export function submitExam(
  course: CourseCache,
  input: ExamInput,
  editing: string | null = null,
  id?: string,
): { course: CourseCache; message?: string } | { course: null; message: string } {
  let next = input;
  let message: string | undefined;
  if ((input.kind ?? "exam") === "exam") {
    const chosen = input.modules ?? coverage(addExam(course, { ...input, modules: undefined }, "probe"), "user:probe");
    const check = checkExamModules(chosen, course.modules);
    if (!check.ok) return { course: null, message: check.message };
    next = { ...input, modules: check.modules };
    message = check.message;
  }
  return { course: editing ? editExam(course, editing, next) : addExam(course, next, id), message };
}
