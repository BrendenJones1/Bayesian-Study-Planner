# Video script: Bayesian Study Planner (target 4:25, hard limit 5:00)

Recorded from branch `claude/issue-286`, so the priority presets are **Grades first 0.5, Balanced 1,
Wellbeing first 2** (not the 1 / 5 / 20 on `main`). The animation reads the presets from
`priors/tables/cpts-v3.json` and prints them on screen in Part A, segment 5.

| Part | What | Time |
| --- | --- | --- |
| A | Manim animation with voice-over (`media/videos/bsp_demo/1080p30/Full.mp4`) | 0:00 to 2:45 |
| B | Live extension demo | 2:45 to 4:25 |

## Before you record (5 minutes)

1. Open the popup with **Stress = low** and **Priority = Balanced**. Check these numbers, because
   the animation shows them:
   - Every table's E[stress next] column reads `0.3091` at 0 h and `0.3185` at 1 h.
   - COSC 329, 1 h row: `0.8431`, `0.3185`, EU `0.5246`, Planned.
   - Plan: COSC 421 4 h, COSC 329 1 h, PSYO 111 1 h, plan EU `2.2022`.
   If the stress column differs, a deadline has entered tomorrow's window or the tap is not low. If only
   the chances differ (a new grade was posted), edit `POPUP` at the top of `bsp_demo.py` and re-render.
2. Rehearse the three input changes in Part B once and note what the plan becomes. Two of the
   results are near-ties on the rounded numbers, so read the result off your screen:
   - Stress = med, Balanced: the stress column becomes `0.4639` (0 h) and `0.4768` (1 h). The plan is
     either still 6 h or drops to 3 h.
   - Stress = low, Wellbeing first: the plan drops to 2 or 3 hours (COSC 421 and COSC 329 only).
3. Click **Plan today** once and confirm the blocks appear in Google Calendar. Keep the calendar
   open in a second tab on today's day view.
4. Zoom the popup (Cmd +) until the table numbers are readable at 1080p. Close other tabs and turn
   on Do Not Disturb.
5. The popup shows your real grades, and the video will be public. Scroll past the graded-items
   list quickly if you would rather not show it.

## Part A: voice-over for the animation (2:45)

Each segment has about a second of slack at its end. Speak at a normal pace; if you fall behind,
pause the video with the space bar and keep talking.

**Segment 1, title and pipeline (0:00 to 0:19)**

> Hi, I'm Brenden Jones, and this is the Bayesian Study Planner: a Chrome extension that reads my
> grades and exam dates from Canvas, picks how many hours to study for each course today, from zero
> to five, by maximizing expected utility, and puts those blocks on my Google Calendar.

**Segment 2, the model (0:19 to 0:55)**

> The model is two Bayesian networks. The grade network runs from course difficulty and study so
> far, through each module's difficulty and my mastery of it, to exam standing and my final percent.
> The stress network predicts tomorrow's stress from deadline load and today's stress.
> Teal tables are learned from data with Laplace smoothing, amber ones are hand-built, grey ones are
> deterministic. There is no action node: a decision layer outside sets Study hours to each of zero
> through five, and queries two variables, Final percent and Stress next.

Cues: grade network draws 0:22 to 0:33, stress network at 0:33, colours pulse at 0:39 (teal), 0:42
(amber), 0:44 (grey), decision layer at 0:46, Study hours ring at 0:49, query rings at 0:51.

**Segment 3, one CPT by hand (0:55 to 1:29)**

> Here's one table by hand: Stress next, given Stress now and Load tomorrow, learned from the
> StudentLife dataset. Take the row where stress now is low and tomorrow's load is low. The next
> day's stress was low 51 times, medium 47 times and high 9 times: 107 in total. Laplace smoothing
> adds one to each count, so we divide by 107 plus 3. That gives 52, 48 and 10 over 110. The
> medium-load row works the same way, and no learned entry is ever zero.

Cues: counts at 1:05, total at 1:09, the +1s at 1:12, fractions at 1:17, CPT row at 1:20, second
row at 1:23.

**Segment 4, inference by hand (1:29 to 2:05)**

> Now inference, with my real evidence from today. I tapped my stress as low. Canvas shows no
> deadlines in the three days from tomorrow, so base load is low. My nearest exam is seven days
> away. Say I study one hour. The hand-built table moves tomorrow's load up one level with
> probability theta times hours times a cram factor: 0.2. So we mix the two rows we just learned,
> eighty to twenty, and weight low, medium and high as zero, a half and one. Expected stress
> tomorrow: 0.3185.

Cues: evidence chips at 1:32, 1:35, 1:38, 1:41; step 1 at 1:43; step 2 at 1:51; step 3 at 1:56;
result at 2:00.

**Segment 5, the decision (2:05 to 2:27)**

> The decision layer does this for all six actions. For COSC 329, one hour gives a 0.8431 chance of
> reaching my 80 percent target. Subtract lambda, which is one on Balanced, times 0.3185, and the
> expected utility is 0.5246. An exact dynamic program then shares today's free hours across my
> courses.

**Segment 6, greedy versus DP (2:27 to 2:45)**

> I first planned to pick hours greedily, one hour at a time. But the reward is the chance of
> crossing a threshold. Here the first hour looks worthless, so greedy stops at zero, while the
> third hour is the one that pays, and the exact DP finds it. So the plan always comes from the DP,
> and greedy is kept only as a comparison. Now let's see it live.

Cues: greedy card at 2:31, DP card at 2:37, the comparison rates at 2:41. The course on screen is
the illustrative example from the design doc, not one of your courses.

## Part B: live demo (1:40)

**B1, what it reads (about 12 s).** Popup at the top, then scroll briefly to a course's graded items
and back up.

> This is the extension on my real UBC Canvas account. It only reads from Canvas, and nothing leaves
> my browser except to my own Google Calendar. For each course it lists the graded items it uses as
> evidence.

**B2, input and output (about 21 s).** Scroll to Stress today and the plan line, then to the COSC 329
table. Point at the 1 h row with the mouse.

> The inputs are my stress tap, my priority, and six free hours from Google Calendar's free/busy.
> The output is today's plan: four hours for COSC 421, one for COSC 329, one for PSYO 111. Here is the
> COSC 329 table with all six actions. The one-hour row is exactly what we computed: 0.8431 minus
> 0.3185 is 0.5246, and it's marked Planned.

**B3, change the stress input (about 15 s).** Click **med** under Stress today. Then click **low** again.

> Now I change an input and tap my stress to medium. The stress column jumps from 0.3091 to 0.4639,
> but the chance column doesn't move. Stress never changes the predicted grade for students like
> me. It only changes which action is chosen.

If the plan line changed, add: "and the plan drops to three hours."

**B4, change the priority (about 13 s).** Set Priority to **Wellbeing first**. Then set it back to
**Balanced**.

> If I switch my priority to Wellbeing first, lambda goes from one to two, so every hour has to buy
> more. The plan shrinks from six hours to (read it off the screen: two or three).

**B5, the calendar (about 14 s).** Click **Plan today**, switch to the Google Calendar tab.

> Plan today writes the plan to Google Calendar, one block per course, fitted into my free time.
> The titles carry only the course code and the hours, never grades or probabilities.

**B6, working, not working, progress (about 24 s).** Back on the popup, scroll to DATA 310 ("no exam
date set").

> What's working: Canvas evidence, both networks with exact inference tested against pgmpy, five
> tables learned from data, the exact plan search, and the calendar in both directions, plus a
> Python pipeline that runs the same model on simulated struggling, typical and advanced students.
> What isn't: a course without an exam date, like DATA 310 here, isn't planned until I add one, and
> the stress effect is small. What's left is the written report and packaging the release. Thanks
> for watching.

## Recording and editing on a Mac

Fastest route, QuickTime only, no editor needed:

1. **Part A.** Open `Full.mp4` in QuickTime Player and enter full screen (Ctrl Cmd F). Press
   Cmd Shift 5, choose Record Entire Screen, and under Options pick your microphone. Click Record,
   move the mouse to a screen edge, press space to start the video and read Part A. Stop with the
   stop button in the menu bar (or Cmd Ctrl Esc).
2. **Part B.** Same recorder, this time with Chrome in front. Read Part B while clicking.
3. **Join.** Open the Part A recording in QuickTime Player, choose Edit > Add Clip to End and pick
   the Part B recording. Use Edit > Trim (Cmd T) on each clip to cut the dead time at its start and
   end. Check the total is under 5:00.
4. **Export.** File > Export As > 1080p.
5. **Upload.** YouTube as Unlisted, or Google Drive with General access set to "Anyone with the
   link: Viewer". Open the link in a private window to confirm it plays without signing in.

If you have iMovie and ten spare minutes: drop `Full.mp4` on the timeline, click the microphone
under the viewer to record the voice-over while it plays (you can redo one segment at a time), drop
the Part B screen recording after it, then File > Share > File at 1080p.

## Re-rendering

```
cd video
.venv/bin/manim -r 1920,1080 --fps 30 bsp_demo.py Full        # whole animation, about 2:45
.venv/bin/manim -ql bsp_demo.py S5Decision                    # one segment, fast preview
```

Segments: `S1Title`, `S2Model`, `S3Learn`, `S4Infer`, `S5Decision`, `S6Greedy`.

## Rubric check

- **Overview (5):** name and topic in segment 1; the steps (Canvas, networks, expected utility, DP,
  calendar) in segment 1; course requirements in segments 2 to 6 (learned CPTs with Laplace
  smoothing, inference task and query variables, three or more actions, utility, calendar API, and
  the greedy versus DP design decision).
- **Progress (5):** B6 states what is done and what is left.
- **Feature demo (10):** B2 states input and output; B3 and B4 change an input and show the output
  change; B5 shows the calendar; B6 says what does not work.
