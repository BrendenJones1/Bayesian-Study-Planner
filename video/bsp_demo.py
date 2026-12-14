"""Manim visual for the Bayesian Study Planner video (v3 model, branch claude/issue-286).

Render the whole thing (about 2:42, 1080p30):
    .venv/bin/manim -r 1920,1080 --fps 30 bsp_demo.py Full
Render one segment while iterating:
    .venv/bin/manim -ql bsp_demo.py S3Learn

Every model number is read from priors/tables/cpts-v3.json at render time, so the worked example
cannot drift from the shipped tables. The only numbers typed here are the ones read off the popup
on Dec 2, 2026 (POPUP below): if the popup shows different chances when you record, edit POPUP and
re-render S5Decision (or Full).
"""

import json
import os
from pathlib import Path

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    Rectangle,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Text,
    VGroup,
    Write,
    config,
)

# ----------------------------------------------------------------------------------------------
# Model numbers: read from the shipped tables, never typed
# ----------------------------------------------------------------------------------------------
CPTS = json.loads((Path(__file__).resolve().parent.parent / "priors/tables/cpts-v3.json").read_text())
_T = CPTS["tables"]
ALPHA = CPTS["alpha"]  # 1.0
THETA = CPTS["constants"]["THETA"]  # 0.2
CRAM = CPTS["constants"]["CRAM"]["d3_7"]  # 1.0: the nearest exam is 7 days away
WEIGHTS = CPTS["constants"]["STRESS_WEIGHTS"]  # 0, 0.5, 1
LAMBDAS = CPTS["constants"]["LAMBDA_PRESETS"]  # 0.5 / 1 / 2 on claude/issue-286
LAM = LAMBDAS["balanced"]
assert (LAMBDAS["grades"], LAM, LAMBDAS["wellbeing"]) == (0.5, 1.0, 2.0), "expected the #286 presets"

# CPT #18, the two rows used today: Stress now = low, Load tomorrow = low / med
N_LOW = _T["stress_next"]["counts"][0][0]  # [51, 47, 9]
N_MED = _T["stress_next"]["counts"][0][1]  # [27, 28, 8]


def laplace(counts: list[int]) -> list[float]:
    """(N(x,u) + alpha) / (N(u) + alpha * |X|), invariant 5a."""
    return [(n + ALPHA) / (sum(counts) + ALPHA * len(counts)) for n in counts]


P_LOW, P_MED = laplace(N_LOW), laplace(N_MED)
for mine, shipped in ((P_LOW, _T["stress_next"]["values"][0][0]), (P_MED, _T["stress_next"]["values"][0][1])):
    assert all(abs(a - b) < 1e-12 for a, b in zip(mine, shipped)), "hand calculation must equal the shipped table"


def stress_next(hours: int) -> tuple[float, list[float], float]:
    """P(load up), P(Stress next) and E[Stress next] for Stress now = low, Base load tomorrow = low, 3-7 days left."""
    up = min(1.0, THETA * hours * CRAM)  # CPT #17
    dist = [(1 - up) * a + up * b for a, b in zip(P_LOW, P_MED)]
    return up, dist, sum(w * p for w, p in zip(WEIGHTS, dist))


S = [stress_next(h)[2] for h in range(6)]  # 0.3091 0.3185 0.3279 0.3373 0.3467 0.3561

# ----------------------------------------------------------------------------------------------
# Read off the popup (Dec 2, 2026, Balanced, stress tapped low). Edit if yours differs.
# ----------------------------------------------------------------------------------------------
POPUP = {
    "course": "COSC 329",
    "target": 80,
    "p": [0.8230, 0.8431, 0.8431, 0.8431, 0.8431, 0.8431],  # P(final >= 80 %) for 0..5 h
    "plan": [("COSC 421", 1, 0.8159), ("COSC 329", 1, 0.8431), ("PSYO 111", 1, 0.7765)],  # 1:30 pm state, after reset
    "H": 3,
    "plan_eu": 2.0982,
}
_plan_total = min(sum(h for _, h, _ in POPUP["plan"]), 5)  # stress is evaluated at min(total, 5)
assert abs(sum(p for _, _, p in POPUP["plan"]) - LAM * S[_plan_total] - POPUP["plan_eu"]) < 5e-4, "plan EU check"

NAME = "Brenden Jones"

# ----------------------------------------------------------------------------------------------
# Look
# ----------------------------------------------------------------------------------------------
BG = "#0d1117"
INK = "#e6edf3"
MUTED = "#8b949e"
FAINT = "#30363d"
TEAL = "#2dd4bf"  # learned by counting (#5, #6, #10, #16, #18)
BLUE = "#60a5fa"  # linking table (#11)
AMBER = "#fbbf24"  # hand-built (#4, #7, #17)
GREY = "#a1a1aa"  # deterministic (#8, #9, #12)
ROOT = "#c9d1d9"  # evidence roots
PINK = "#f472b6"  # query variables and the number we follow
FONT = "Helvetica Neue"
MONO = "Menlo"

config.background_color = BG


def T(s: str, size: float = 24, color: str = INK, bold: bool = False, mono: bool = False) -> Text:
    """Text rendered large then scaled down (small Pango sizes kern badly)."""
    t = Text(s, font=MONO if mono else FONT, font_size=48, color=color, weight="BOLD" if bold else "NORMAL",
             line_spacing=0.8)
    return t.scale(size / 48)


def TC(s: str, size: float = 24, color: str = INK, bold: bool = False, buff: float = 0.07) -> VGroup:
    """Multi-line text with every line centred."""
    return VGroup(*[T(line, size, color, bold) for line in s.split("\n")]).arrange(DOWN, buff=buff)


def f4(x: float) -> str:
    return f"{x:.4f}"


class Clock:
    """Cue points in seconds from the start of a segment, so the animation follows the voice-over."""

    def __init__(self, scene: Scene):
        self.s, self.t0 = scene, scene.renderer.time

    def at(self, t: float) -> None:
        dt = self.t0 + t - self.s.renderer.time
        if dt > 1 / 30:
            self.s.wait(dt)


def wipe(s: Scene) -> None:
    if os.environ.get("BSP_NOWIPE"):  # still-frame checks: keep the finished layout on screen
        return
    if s.mobjects:
        s.play(*[FadeOut(m) for m in s.mobjects], run_time=0.5)


def header(title: str, sub: str = "") -> VGroup:
    g = VGroup(T(title, 30, bold=True))
    if sub:
        g.add(T(sub, 19, MUTED))
    g.arrange(DOWN, buff=0.12, aligned_edge=LEFT).to_corner(UP + LEFT, buff=0.45)
    return g


def node(label: str, num: str, color: str, pos: tuple[float, float], w: float = 1.75, h: float = 0.66,
         size: float = 15.5) -> VGroup:
    box = RoundedRectangle(width=w, height=h, corner_radius=0.11, stroke_color=color, stroke_width=2.2,
                           fill_color=color, fill_opacity=0.13)
    txt = TC(label, size)
    tag = T(num, 10.5, color).move_to(box.get_corner(UP + LEFT) + 0.2 * RIGHT + 0.13 * DOWN)
    g = VGroup(box, txt, tag).move_to([pos[0], pos[1], 0])
    g.box = box
    return g


def _edge_point(box, toward):
    c = box.get_center()
    d = toward - c
    sx = (box.width / 2) / abs(d[0]) if abs(d[0]) > 1e-6 else 1e9
    sy = (box.height / 2) / abs(d[1]) if abs(d[1]) > 1e-6 else 1e9
    return c + d * min(sx, sy)


def edge(a: VGroup, b: VGroup, color: str = MUTED) -> Arrow:
    return Arrow(_edge_point(a.box, b.box.get_center()), _edge_point(b.box, a.box.get_center()), buff=0.05,
                 stroke_width=2.2, color=color, tip_length=0.15, max_tip_length_to_length_ratio=0.5,
                 max_stroke_width_to_length_ratio=20)


# ----------------------------------------------------------------------------------------------
# Segment 1: title and pipeline (19 s)
# ----------------------------------------------------------------------------------------------
def seg_title(s: Scene) -> None:
    c = Clock(s)
    title = T("Bayesian Study Planner", 56, bold=True)
    who = T(NAME, 26, MUTED)
    tag = T("A study plan chosen by expected utility:  the chance of reaching a grade target, minus a stress cost",
            20, INK)
    VGroup(title, who, tag).arrange(DOWN, buff=0.28).move_to([0, 1.9, 0])
    s.play(Write(title), run_time=1.2)
    s.play(FadeIn(who, shift=0.15 * UP), run_time=0.6)
    s.play(FadeIn(tag), run_time=0.8)

    steps = [
        ("Canvas", "grades, exam dates,\ndeadlines (read-only)", ROOT),
        ("Two Bayesian\nnetworks", "grade and stress,\nexact inference", TEAL),
        ("Expected utility", "six actions per course:\n0, 1, 2, 3, 4, 5 hours", PINK),
        ("Exact DP", "best plan within\ntoday's free hours", AMBER),
        ("Google Calendar", "free/busy in,\nstudy blocks out", BLUE),
    ]
    cards = VGroup()
    for name, sub, col in steps:
        box = RoundedRectangle(width=2.45, height=1.75, corner_radius=0.14, stroke_color=col, stroke_width=2.2,
                               fill_color=col, fill_opacity=0.1)
        txt = VGroup(TC(name, 19, bold=True), TC(sub, 13.5, MUTED)).arrange(DOWN, buff=0.16)
        cards.add(VGroup(box, txt))
    cards.arrange(RIGHT, buff=0.32).move_to([0, -1.5, 0])
    arrows = [Arrow(cards[i].get_right(), cards[i + 1].get_left(), buff=0.04, stroke_width=2.5, color=MUTED,
                    tip_length=0.14, max_tip_length_to_length_ratio=0.6, max_stroke_width_to_length_ratio=30)
              for i in range(4)]
    for i, t in enumerate((5.0, 7.5, 10.0, 13.0, 15.5)):
        c.at(t)
        s.play(FadeIn(cards[i], shift=0.2 * UP), *([Create(arrows[i - 1])] if i else []), run_time=0.7)
    c.at(19.0)
    wipe(s)


# ----------------------------------------------------------------------------------------------
# Segment 2: the model (35 s)
# ----------------------------------------------------------------------------------------------
def seg_model(s: Scene) -> None:
    c = Clock(s)
    head = header("The model: two Bayesian networks, and a decision layer outside")
    s.play(FadeIn(head), run_time=0.6)

    n = {
        # grade network
        "cd": node("Course\ndifficulty", "1", ROOT, (-5.85, 2.3)),
        "ssf": node("Study so far", "2", ROOT, (-3.25, 2.3)),
        "d": node("Difficulty Dᵢ", "5", TEAL, (-5.85, 1.15)),
        "m": node("Mastery Mᵢ", "6", TEAL, (-3.25, 1.15)),
        "prep": node("Preparation", "7", AMBER, (-0.95, 1.15)),
        "ed": node("Exam\ndifficulty", "8", GREY, (-5.85, 0.0)),
        "om": node("Overall\nmastery", "9", GREY, (-3.25, 0.0)),
        "es": node("Exam standing\n(decile)", "10", TEAL, (-1.9, -1.1), w=2.0),
        "ep": node("Exam %", "11", BLUE, (0.3, -1.1)),
        "cw": node("Coursework %", "13", ROOT, (-1.9, -2.1), w=2.0),
        "fin": node("Final %", "12", GREY, (0.3, -2.1)),
        # shared roots
        "hrs": node("Study hours", "4", AMBER, (1.25, 2.3)),
        "days": node("Days left", "3", ROOT, (3.25, 2.3)),
        # stress network
        "base": node("Base load\ntomorrow", "15", ROOT, (5.7, 2.3)),
        "lt": node("Load\ntomorrow", "17", AMBER, (3.6, 0.95)),
        "ln": node("Load now", "14", ROOT, (5.85, 0.95)),
        "sn": node("Stress now", "16", TEAL, (5.85, -0.2)),
        "sx": node("Stress next", "18", TEAL, (4.4, -1.35)),
    }
    grade_edges = [("cd", "d"), ("ssf", "m"), ("d", "m"), ("ssf", "prep"), ("hrs", "prep"), ("days", "prep"),
                   ("d", "ed"), ("m", "om"), ("ed", "es"), ("om", "es"), ("prep", "es"), ("es", "ep"),
                   ("ep", "fin"), ("cw", "fin")]
    stress_edges = [("ln", "sn"), ("base", "lt"), ("hrs", "lt"), ("days", "lt"), ("sn", "sx"), ("lt", "sx")]
    e = {(a, b): edge(n[a], n[b]) for a, b in grade_edges + stress_edges}

    plate = RoundedRectangle(width=4.8, height=0.96, corner_radius=0.1, stroke_color=MUTED, stroke_width=1.3)
    plate.move_to([-4.55, 1.15, 0])
    plate_lbl = T("× K exam modules (3 to 8)", 11, MUTED).move_to([-4.55, 0.52, 0])
    g_lbl = T("GRADE NETWORK", 14, MUTED, bold=True).move_to([-5.95, 2.95, 0])
    s_lbl = T("STRESS NETWORK", 14, MUTED, bold=True).move_to([5.6, 2.95, 0])
    shared_lbl = T("shared roots", 12, MUTED).move_to([2.25, 2.85, 0])

    def show(names: list[str], rt: float) -> None:
        mobs = []
        for k in names:
            mobs.append(FadeIn(n[k], scale=0.9))
            mobs += [Create(e[p]) for p in e if p[1] == k]
        s.play(LaggedStart(*mobs, lag_ratio=0.25), run_time=rt)

    # grade network, in the order the voice-over names it
    c.at(2.2)
    s.play(FadeIn(g_lbl), run_time=0.3)
    show(["cd", "ssf"], 1.2)
    s.play(FadeIn(n["hrs"]), FadeIn(n["days"]), FadeIn(shared_lbl), run_time=0.5)
    c.at(5.5)
    s.play(Create(plate), FadeIn(plate_lbl), run_time=0.5)
    show(["d", "m", "prep"], 1.6)
    c.at(8.5)
    show(["ed", "om", "es"], 1.8)
    c.at(11.0)
    show(["ep", "cw", "fin"], 1.6)
    # stress network
    c.at(13.5)
    s.play(FadeIn(s_lbl), run_time=0.3)
    show(["base", "ln", "lt", "sn", "sx"], 2.6)

    # legend
    rows = [(TEAL, "Learned from data, Laplace-smoothed"),
            (BLUE, "Linking table from UBC Grades"),
            (AMBER, "Hand-built"),
            (GREY, "Deterministic"),
            (ROOT, "Root: observed evidence")]
    legend = VGroup()
    for col, txt in rows:
        sw = RoundedRectangle(width=0.3, height=0.2, corner_radius=0.05, stroke_color=col, stroke_width=2,
                              fill_color=col, fill_opacity=0.25)
        legend.add(VGroup(sw, T(txt, 12, INK)).arrange(RIGHT, buff=0.14))
    legend.arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to([-5.15, -1.85, 0]).align_to(n["cd"], LEFT)
    src = T("OULAD (grades)  ·  StudentLife (stress)", 10.5, MUTED).next_to(legend, DOWN, buff=0.14)
    src.align_to(legend, LEFT)

    def pulse(keys: list[str], col: str, rt: float = 1.4) -> None:
        rings = VGroup(*[SurroundingRectangle(n[k].box, color=col, buff=0.06, corner_radius=0.14, stroke_width=4)
                         for k in keys])
        s.play(FadeIn(rings), run_time=rt * 0.3)
        s.wait(rt * 0.4)
        s.play(FadeOut(rings), run_time=rt * 0.3)

    c.at(19.0)
    s.play(FadeIn(legend[0]), FadeIn(legend[1]), FadeIn(src), run_time=0.4)
    pulse(["d", "m", "es", "sn", "sx", "ep"], TEAL, 2.4)
    c.at(22.5)
    s.play(FadeIn(legend[2]), run_time=0.3)
    pulse(["prep", "lt", "hrs"], AMBER, 1.4)
    c.at(24.5)
    s.play(FadeIn(legend[3]), FadeIn(legend[4]), run_time=0.3)
    pulse(["ed", "om", "fin"], GREY, 1.4)

    # decision layer, outside
    bar = RoundedRectangle(width=9.0, height=0.84, corner_radius=0.14, stroke_color=PINK, stroke_width=2.4,
                           fill_color=PINK, fill_opacity=0.08).move_to([2.25, -3.38, 0])
    bar_txt = VGroup(
        T("DECISION LAYER  (outside the networks: no action node)", 12.5, PINK, bold=True),
        T("for a in {0, 1, 2, 3, 4, 5} h:   EU(a) = P(Final % ≥ target | a)  −  λ · E[Stress next | a]", 14.5),
    ).arrange(DOWN, buff=0.1).move_to(bar)
    c.at(26.5)
    s.play(FadeIn(bar), FadeIn(bar_txt), run_time=0.8)
    c.at(29.0)
    hrs_ring = SurroundingRectangle(n["hrs"].box, color=PINK, buff=0.06, corner_radius=0.14, stroke_width=4)
    hrs_note = TC("set as evidence to\neach of 0 … 5 h", 12, PINK).next_to(n["hrs"], LEFT, buff=0.18)
    s.play(Create(hrs_ring), FadeIn(hrs_note), run_time=0.7)
    c.at(31.0)
    q_rings = VGroup(*[SurroundingRectangle(n[k].box, color=PINK, buff=0.06, corner_radius=0.14, stroke_width=4)
                       for k in ("fin", "sx")])
    q_lbls = VGroup(T("query variable", 12, PINK).next_to(n["fin"], RIGHT, buff=0.16),
                    T("query variable", 12, PINK).next_to(n["sx"], DOWN, buff=0.12).shift(0.95 * RIGHT))

    def down(k: str) -> Arrow:
        return Arrow(n[k].get_bottom(), [n[k].get_x(), bar.get_top()[1], 0], buff=0.08, stroke_width=2.5, color=PINK,
                     tip_length=0.15, max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=20)

    s.play(Create(q_rings), FadeIn(q_lbls), Create(down("fin")), Create(down("sx")), run_time=0.9)
    c.at(35.0)
    wipe(s)


# ----------------------------------------------------------------------------------------------
# Shared pieces for segments 3 and 4
# ----------------------------------------------------------------------------------------------
COLS = [-6.0, -4.35, -2.2, -0.75, 0.7, 2.45]  # x of: stress now, load tomorrow, low, med, high, total


def _cell(txt: str, x: float, y: float, color: str = INK, size: float = 19, mono: bool = True) -> Text:
    return T(txt, size, color, mono=mono).move_to([x, y, 0])


# ----------------------------------------------------------------------------------------------
# Segment 3: one CPT by hand (34 s)
# ----------------------------------------------------------------------------------------------
def seg_learn(s: Scene) -> None:
    c = Clock(s)
    head = header("One table by hand:  P(Stress next | Stress now, Load tomorrow)",
                  "CPT #18, learned from StudentLife: 895 pairs of consecutive response days, counted into a CSV")
    s.play(FadeIn(head), run_time=0.6)

    # the three nodes involved
    a = node("Stress now", "16", TEAL, (4.2, 2.0), w=1.6)
    b = node("Load\ntomorrow", "17", AMBER, (6.05, 2.0), w=1.6)
    x = node("Stress next", "18", TEAL, (5.12, 0.75), w=1.7)
    mini = VGroup(a, b, x, edge(a, x), edge(b, x))
    s.play(FadeIn(mini), run_time=0.6)

    formula = VGroup(
        T("Laplace smoothing, α = 1:", 17, MUTED),
        T("P(x | u)  =  ( N(x, u) + 1 )  /  ( N(u) + 3 )", 22, mono=True),
        T("N = count in the CSV,   3 = number of stress levels", 14, MUTED),
    ).arrange(DOWN, buff=0.14, aligned_edge=LEFT).move_to([-3.3, 1.75, 0]).align_to(head, LEFT)
    c.at(3.0)
    s.play(FadeIn(formula), run_time=0.7)

    # table skeleton
    y_h, y1, y2, y3, y4 = 0.25, -0.45, -1.1, -1.75, -2.75
    hdr = VGroup(
        _cell("Stress now", COLS[0], y_h, MUTED, 14, False), _cell("Load tomorrow", COLS[1], y_h, MUTED, 14, False),
        _cell("next = low", COLS[2], y_h, MUTED, 14, False), _cell("next = med", COLS[3], y_h, MUTED, 14, False),
        _cell("next = high", COLS[4], y_h, MUTED, 14, False), _cell("total N(u)", COLS[5], y_h, MUTED, 14, False),
    )
    rule = Line([-6.8, y_h - 0.25, 0], [3.3, y_h - 0.25, 0], stroke_width=1.2, color=FAINT)
    cond1 = VGroup(_cell("low", COLS[0], y1, size=18, mono=False), _cell("low", COLS[1], y1, size=18, mono=False))
    lbl_counts = T("counts", 12, MUTED).move_to([3.9, y1, 0]).align_to([3.35, 0, 0], LEFT)
    c.at(6.5)
    s.play(FadeIn(hdr), Create(rule), FadeIn(cond1), run_time=0.7)

    counts = VGroup(*[_cell(str(v), COLS[2 + i], y1) for i, v in enumerate(N_LOW)])
    c.at(10.5)
    s.play(LaggedStart(*[FadeIn(m, shift=0.15 * DOWN) for m in counts], lag_ratio=0.5), FadeIn(lbl_counts),
           run_time=2.4)
    total = _cell(str(sum(N_LOW)), COLS[5], y1)
    c.at(14.2)
    s.play(FadeIn(total), run_time=0.5)

    # + 1 on each count, + 3 on the total
    plus = VGroup(*[T("+1", 15, PINK, mono=True).next_to(counts[i], RIGHT, buff=0.1) for i in range(3)],
                  T("+3", 15, PINK, mono=True).next_to(total, RIGHT, buff=0.1))
    c.at(17.0)
    s.play(LaggedStart(*[FadeIn(m, shift=0.1 * UP) for m in plus], lag_ratio=0.3), run_time=1.8)

    den = sum(N_LOW) + 3
    fracs = VGroup(*[_cell(f"{v + 1}/{den}", COLS[2 + i], y2, PINK) for i, v in enumerate(N_LOW)])
    lbl_fr = T("(N + 1) / (N(u) + 3)", 12, MUTED).move_to([3.9, y2, 0]).align_to([3.35, 0, 0], LEFT)
    c.at(22.0)
    s.play(LaggedStart(*[FadeIn(m, shift=0.15 * DOWN) for m in fracs], lag_ratio=0.4), FadeIn(lbl_fr), run_time=1.8)
    probs = VGroup(*[_cell(f4(p), COLS[2 + i], y3, INK, 21) for i, p in enumerate(P_LOW)])
    box1 = SurroundingRectangle(probs, color=TEAL, buff=0.14, corner_radius=0.1, stroke_width=2)
    lbl_p = T("the CPT row", 12, TEAL).move_to([3.9, y3, 0]).align_to([3.35, 0, 0], LEFT)
    c.at(25.0)
    s.play(FadeIn(probs), Create(box1), FadeIn(lbl_p), run_time=0.9)

    # second row, compact
    den2 = sum(N_MED) + 3
    cond2 = VGroup(_cell("low", COLS[0], y4, size=18, mono=False), _cell("med", COLS[1], y4, size=18, mono=False))
    row2 = VGroup(*[
        VGroup(T(f"({v}+1)/{den2}", 12.5, MUTED, mono=True), T(f4(P_MED[i]), 21, mono=True)).arrange(DOWN, buff=0.26)
        .move_to([COLS[2 + i], y4, 0]) for i, v in enumerate(N_MED)])
    tot2 = _cell(str(sum(N_MED)), COLS[5], y4, MUTED, 17)
    box2 = SurroundingRectangle(VGroup(*[r[1] for r in row2]), color=TEAL, buff=0.11, corner_radius=0.1,
                                stroke_width=2)
    c.at(28.0)
    s.play(FadeIn(cond2), FadeIn(row2), FadeIn(tot2), Create(box2), run_time=1.0)
    note = T("Every learned table is built this way, so no learned entry is ever zero.", 15, MUTED)
    note.move_to([0, -3.65, 0]).align_to(head, LEFT)
    c.at(30.5)
    s.play(FadeIn(note), run_time=0.6)
    c.at(34.0)
    wipe(s)


# ----------------------------------------------------------------------------------------------
# Segment 4: inference by hand (35 s)
# ----------------------------------------------------------------------------------------------
def seg_infer(s: Scene) -> None:
    c = Clock(s)
    head = header("Inference by hand:  E[Stress next | evidence, Study hours = 1]",
                  "The evidence is today's real popup (Dec 2). The extension and pgmpy's VariableElimination "
                  "do this exactly.")
    s.play(FadeIn(head), run_time=0.6)

    # stress network on the left
    X0 = -4.3
    hrs = node("Study hours", "4", AMBER, (X0 - 1.75, 1.75), w=1.55)
    days = node("Days left", "3", ROOT, (X0, 1.75), w=1.55)
    base = node("Base load\ntomorrow", "15", ROOT, (X0 + 1.75, 1.75), w=1.55)
    lt = node("Load\ntomorrow", "17", AMBER, (X0, 0.05), w=1.6)
    sn = node("Stress now", "16", TEAL, (X0 - 1.75, -1.25), w=1.55)
    sx = node("Stress next", "18", TEAL, (X0, -2.6), w=1.7)
    edges = VGroup(edge(hrs, lt), edge(days, lt), edge(base, lt), edge(sn, sx), edge(lt, sx))
    s.play(FadeIn(VGroup(hrs, days, base, lt, sn, sx)), FadeIn(edges), run_time=0.8)

    def chip(txt: str, at: VGroup, where=UP) -> VGroup:
        t = T(txt, 12.5, BG, bold=True)
        bgr = RoundedRectangle(width=t.width + 0.22, height=t.height + 0.16, corner_radius=0.08, stroke_width=0,
                               fill_color=PINK, fill_opacity=1)
        return VGroup(bgr, t).next_to(at, where, buff=0.07)

    chips = [chip("low  (my tap)", sn), chip("low  (0 deadlines)", base), chip("7 days: 3 to 7", days),
             chip("1 h", hrs)]
    for t, ch in zip((3.0, 5.5, 9.0, 11.5), chips):
        c.at(t)
        s.play(FadeIn(ch, shift=0.1 * DOWN), run_time=0.5)

    up, dist, e1 = stress_next(1)
    LX = -1.2  # left edge of the working column

    def put(m, y: float):
        return m.move_to([0, y, 0]).align_to([LX, 0, 0], LEFT)

    s1 = VGroup(
        put(T(f"1   LOAD TOMORROW   hand-built CPT #17:  θ = {THETA},  cram = {CRAM:.1f} at 3 to 7 days left", 13.5,
              MUTED, bold=True), 2.1),
        put(T("P(up one level) = min(1, θ × hours × cram)", 17, mono=True), 1.7),
        put(T(f"= {THETA} × 1 × {CRAM:.1f} = {up:.1f}", 17, PINK, mono=True), 1.3).shift(2.28 * RIGHT),
        put(T(f"Load tomorrow:   low {1 - up:.1f}    med {up:.1f}", 17, mono=True), 0.85),
    )
    c.at(14.0)
    s.play(FadeIn(s1[0]), FadeIn(s1[1]), run_time=0.8)
    c.at(17.0)
    s.play(FadeIn(s1[2]), run_time=0.6)
    c.at(19.5)
    s.play(FadeIn(s1[3]), run_time=0.6)

    # step 2: the mixture, in columns
    vx = [LX + 2.35, LX + 3.75, LX + 5.15]
    ys = [-0.45, -0.9, -1.4]
    s2_title = put(T("2   STRESS NEXT   mix the two learned rows of CPT #18", 13.5, MUTED, bold=True), 0.3)
    col_hdr = VGroup(*[T(n_, 12, MUTED).move_to([x, -0.08, 0]) for n_, x in zip(("low", "med", "high"), vx)])
    pre = VGroup(*[T(t, 17, col, mono=True).move_to([0, y, 0]).align_to([LX + 1.55, 0, 0], RIGHT)
                   for t, y, col in ((f"{1 - up:.1f} ×", ys[0], INK), (f"+ {up:.1f} ×", ys[1], INK), ("=", ys[2], TEAL))])
    vals = [VGroup(*[T(f4(p), 17, col, mono=True).move_to([x, y, 0]) for p, x in zip(v, vx)])
            for v, y, col in ((P_LOW, ys[0], INK), (P_MED, ys[1], INK), (dist, ys[2], TEAL))]
    line = Line([LX + 0.6, -1.15, 0], [LX + 5.8, -1.15, 0], stroke_width=1.2, color=FAINT)
    c.at(22.0)
    s.play(FadeIn(s2_title), FadeIn(col_hdr), FadeIn(pre[0]), FadeIn(pre[1]), FadeIn(vals[0]), FadeIn(vals[1]),
           run_time=0.9)
    c.at(24.5)
    s.play(Create(line), FadeIn(pre[2]), FadeIn(vals[2]), run_time=0.7)

    s3 = VGroup(
        put(T("3   EXPECTED VALUE   weights: low 0, med 0.5, high 1", 13.5, MUTED, bold=True), -1.95),
        put(T(f"0 × {f4(dist[0])} + 0.5 × {f4(dist[1])} + 1 × {f4(dist[2])}", 17, mono=True), -2.35),
    )
    c.at(27.0)
    s.play(FadeIn(s3), run_time=0.8)
    res = T(f"E[Stress next] = {f4(e1)}", 26, PINK, bold=True, mono=True)
    res.move_to([0, -3.15, 0]).align_to([LX + 0.15, 0, 0], LEFT)
    rbox = SurroundingRectangle(res, color=PINK, buff=0.16, corner_radius=0.1, stroke_width=2.5)
    c.at(31.0)
    s.play(FadeIn(res), Create(rbox), run_time=0.8)
    c.at(35.0)
    wipe(s)


# ----------------------------------------------------------------------------------------------
# Segment 5: decision layer (23 s)
# ----------------------------------------------------------------------------------------------
def seg_decide(s: Scene) -> None:
    c = Clock(s)
    head = header("Decision layer:  expected utility of all six actions",
                  f"EU(a) = P(final ≥ target | a)  −  λ · E[stress next | a]\n"
                  f"λ = {LAM:g} on Balanced.   Presets:  Grades first {LAMBDAS['grades']:g}  ·  Balanced {LAM:g}  ·  "
                  f"Well-being first {LAMBDAS['wellbeing']:g}")
    s.play(FadeIn(head), run_time=0.6)

    xs = [-5.9, -3.7, -1.2, 1.0]
    y0, dy = 1.05, 0.46
    title = T(f"{POPUP['course']},  target {POPUP['target']} %", 18, bold=True).move_to([0, y0 + 0.6, 0])
    title.align_to([-6.5, 0, 0], LEFT)
    hdr = VGroup(*[_cell(t, x, y0, MUTED, 13.5, False) for t, x in zip(
        ("Study today", f"P(final ≥ {POPUP['target']} %)", "E[stress next]", "EU"), xs)])
    rule = Line([-6.7, y0 - 0.25, 0], [1.8, y0 - 0.25, 0], stroke_width=1.2, color=FAINT)
    rows = VGroup()
    for h in range(6):
        y = y0 - 0.5 - h * dy
        eu = POPUP["p"][h] - LAM * S[h]
        rows.add(VGroup(_cell(f"{h} h", xs[0], y, size=17), _cell(f4(POPUP["p"][h]), xs[1], y, size=17),
                        _cell(f4(S[h]), xs[2], y, size=17), _cell(f4(eu), xs[3], y, size=17)))
    src = TC("the chance column comes from the grade network,\nby the same exact inference", 12.5, MUTED)
    src.move_to([4.6, y0 - 0.1, 0])
    c.at(1.5)
    s.play(FadeIn(title), FadeIn(hdr), Create(rule), FadeIn(src), run_time=0.5)
    s.play(LaggedStart(*[FadeIn(r, shift=0.1 * DOWN) for r in rows], lag_ratio=0.15), run_time=1.6)

    r1 = rows[1]
    band = SurroundingRectangle(r1, color=PINK, buff=0.1, corner_radius=0.08, stroke_width=2).stretch_to_fit_width(8.6)
    band.move_to([-2.45, r1.get_y(), 0])
    c.at(5.0)
    s.play(Create(band), r1[1].animate.set_color(TEAL), run_time=0.7)
    c.at(10.5)
    by_hand = T("← the number we just computed by hand", 13.5, PINK)
    s.play(r1[2].animate.set_color(PINK), run_time=0.5)
    calc = T(f"{f4(POPUP['p'][1])} − {LAM:g} × {f4(S[1])} = {f4(POPUP['p'][1] - LAM * S[1])}", 17, PINK, mono=True)
    calc.next_to(band, RIGHT, buff=0.25)
    by_hand.next_to(calc, DOWN, buff=0.12).align_to(calc, LEFT)
    c.at(12.5)
    s.play(FadeIn(calc), FadeIn(by_hand), r1[3].animate.set_color(PINK), run_time=0.7)

    plan = ",   ".join(f"{name} {h} h" for name, h, _ in POPUP["plan"])
    total = sum(h for _, h, _ in POPUP["plan"])
    dp = VGroup(
        T(f"EXACT DP OVER COURSES AND TOTAL HOURS  (budget H = {POPUP['H']} h from Google Calendar free/busy)", 13,
          AMBER, bold=True),
        T(f"Plan:  {plan}", 19, bold=True),
        T("Plan EU = " + " + ".join(f4(p) for _, _, p in POPUP["plan"]) +
          f" − {LAM:g} × {f4(S[min(total, 5)])} = {f4(POPUP['plan_eu'])}", 16, mono=True),
        T("stress is counted once, on the day's total hours (totals above 5 h are evaluated at 5 h)", 12, MUTED),
    ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to([0, -3.1, 0]).align_to([-6.5, 0, 0], LEFT)
    c.at(15.5)
    s.play(FadeIn(dp[0]), FadeIn(dp[1]), run_time=0.7)
    c.at(18.0)
    s.play(FadeIn(dp[2]), FadeIn(dp[3]), run_time=0.7)
    c.at(21.5)
    wipe(s)


# ----------------------------------------------------------------------------------------------
# Segment 6: why the plan search is an exact DP and not greedy (18 s)
# ----------------------------------------------------------------------------------------------
# The design's own example, reproduced in eval/results/greedy_vs_dp.md ("The design's own example").
# It is illustrative, not one of my courses. The two rates below are from the same file's summary.
GREEDY_P = [0.30, 0.31, 0.33, 0.60, 0.60, 0.60]  # P(final >= t) for 0..5 h: a threshold, not diminishing
GREEDY_COST = 0.04  # lambda 1 x E[stress next] per hour
GREEDY_SIM = (141, 142)  # group A: simulated runs where greedy found the DP optimum
GREEDY_SYNTH = "68 %"  # group C: 1368 of 2000 synthetic stress-test instances


def seg_greedy(s: Scene) -> None:
    c = Clock(s)
    eu = [p - GREEDY_COST * h for h, p in enumerate(GREEDY_P)]
    best = max(range(6), key=lambda h: eu[h])  # what the exact search finds: 3 h
    first = GREEDY_P[1] - GREEDY_P[0] - GREEDY_COST  # greedy's first step: -0.03, so it stops at 0 h
    assert first < 0 and best == 3 and abs(eu[best] - 0.48) < 1e-9

    head = header("Why the plan search is an exact DP, not greedy",
                  f"Illustrative course from the design doc:  λ = 1,  stress cost {GREEDY_COST:.2f} per hour,  budget 5 h")
    s.play(FadeIn(head), run_time=0.6)

    x0, dx, base, scale = -5.9, 0.95, -2.3, 5.0
    bars, labels = VGroup(), VGroup()
    for h, p in enumerate(GREEDY_P):
        bar = Rectangle(width=0.6, height=p * scale, stroke_color=TEAL, stroke_width=2, fill_color=TEAL,
                        fill_opacity=0.22).move_to([x0 + h * dx, base + p * scale / 2, 0])
        bars.add(bar)
        labels.add(VGroup(T(f"{p:.2f}", 14, mono=True).next_to(bar, UP, buff=0.1),
                          T(f"{h} h", 13, MUTED).next_to(bar, DOWN, buff=0.12)))
    axis = Line([x0 - 0.5, base, 0], [x0 + 5 * dx + 0.5, base, 0], stroke_width=1.5, color=MUTED)
    ylab = T("chance of reaching the target, P(final ≥ t)", 13, MUTED).move_to([x0 + 2.5 * dx, 1.45, 0])
    s.play(Create(axis), LaggedStart(*[FadeIn(b, shift=0.2 * UP) for b in bars], lag_ratio=0.12), FadeIn(labels),
           FadeIn(ylab), run_time=1.6)

    def card(title: str, lines: list[str], result: str, col: str, y: float) -> VGroup:
        txt = VGroup(T(title, 12.5, col, bold=True), *[T(line, 15.5, mono=True) for line in lines],
                     T(result, 19, col, bold=True, mono=True)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        box = RoundedRectangle(width=6.6, height=txt.height + 0.45, corner_radius=0.12, stroke_color=col,
                               stroke_width=2, fill_color=col, fill_opacity=0.07)
        txt.move_to(box).align_to(box, LEFT).shift(0.28 * RIGHT)
        return VGroup(box, txt).move_to([3.6, y, 0])

    greedy = card("GREEDY:  TAKE THE BEST SINGLE HOUR, STOP WHEN NONE HELPS",
                  [f"1st hour: +{GREEDY_P[1] - GREEDY_P[0]:.2f} chance − {GREEDY_COST:.2f} stress = {first:.2f}"],
                  f"stops at 0 h      EU = {eu[0]:.2f}", AMBER, 0.95)
    dp = card("EXACT DP:  COMPARE EVERY TOTAL",
              [f"{best} h: {GREEDY_P[best]:.2f} − {best} × {GREEDY_COST:.2f}"],
              f"plans {best} h        EU = {eu[best]:.2f}", PINK, -1.0)
    c.at(4.0)
    s.play(FadeIn(greedy), bars[0].animate.set_stroke(AMBER, 4), run_time=0.8)
    c.at(10.0)
    s.play(FadeIn(dp), bars[best].animate.set_stroke(PINK, 4).set_fill(PINK, 0.3), run_time=0.8)
    note = T(f"With my model's tables greedy matched the DP on {GREEDY_SIM[0]} of {GREEDY_SIM[1]} simulated runs, but on "
             f"only {GREEDY_SYNTH} of 2,000 synthetic stress tests.  The plan always comes from the DP.", 13, MUTED)
    note.move_to([0, -3.45, 0])
    c.at(13.5)
    s.play(FadeIn(note), run_time=0.6)
    c.at(18.0)
    wipe(s)


# ----------------------------------------------------------------------------------------------
# Scenes
# ----------------------------------------------------------------------------------------------
class S1Title(Scene):
    def construct(self):
        seg_title(self)


class S2Model(Scene):
    def construct(self):
        seg_model(self)


class S3Learn(Scene):
    def construct(self):
        seg_learn(self)


class S4Infer(Scene):
    def construct(self):
        seg_infer(self)


class S5Decision(Scene):
    def construct(self):
        seg_decide(self)


class S6Greedy(Scene):
    def construct(self):
        seg_greedy(self)


class Full(Scene):
    def construct(self):
        for seg in (seg_title, seg_model, seg_learn, seg_infer, seg_decide, seg_greedy):
            seg(self)
