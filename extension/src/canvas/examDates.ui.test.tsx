// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { AddExam } from "../ui/AddExam";
import type { CourseCache } from "./load";

afterEach(cleanup);
const course: CourseCache = {
  canvas_course_id: 1, course_code: "STAT 230", term: null, instructor: null, events: null, syllabus: null, announcements: null,
  modules: [1, 2, 3, 4].map((n) => ({ id: n, name: `Module ${n}` })), items: [],
};

// With no earlier exam every released module starts ticked; the names given are unticked.
function fill(title: string, day: string, unticks: string[]) {
  fireEvent.change(screen.getByLabelText("Exam title"), { target: { value: title } });
  fireEvent.change(screen.getByLabelText("Exam date"), { target: { value: day } });
  for (const p of unticks) fireEvent.click(screen.getByLabelText(p));
}

describe("Add exam form", () => {
  it("an exam with fewer than 3 modules is rejected with a message in the popup", () => {
    const onChange = vi.fn();
    render(<AddExam course={course} onChange={onChange} />);
    fill("Final Exam", "2026-12-12", ["Module 1", "Module 2"]);
    fireEvent.click(screen.getByText("Add exam", { selector: "button" }));
    expect(screen.getByRole("alert").textContent).toMatch(/at least 3 modules/);
    expect(onChange).not.toHaveBeenCalled();
  });

  it("3 modules add the exam", () => {
    const onChange = vi.fn();
    render(<AddExam course={course} onChange={onChange} />);
    fill("Final Exam", "2026-12-12", ["Module 4"]); // 1, 2 and 3 stay ticked
    fireEvent.click(screen.getByText("Add exam", { selector: "button" }));
    expect(onChange).toHaveBeenCalledOnce();
    expect(onChange.mock.calls[0][0].items.at(-1)).toMatchObject({ added_by_you: true, covered_modules: [1, 2, 3] });
  });
});
