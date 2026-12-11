"""TECH2 sprint 2.12.-16.12.2026 -> tech2-sprint.ics (Apple Calendar subscription feed).

Run from the repo root:  python3 tech2/build_tech2.py
Never edit tech2-sprint.ics by hand. The old build_calendar.py / plan.ics (Grindeplan H26) are retired
and must not be run.

Re-planning rules (agreed with Stig 1.12.2026):
- Never rewrite a day that is over. Its blocks keep their content; missed blocks get status "not done".
- Re-spread the remaining content from where Stig actually is.
- UIDs are built from date + slot (not from time or title), so a block that changes title or time is
  updated in place in Apple Calendar instead of duplicated. Do not rename slots on past days.
- After every change: run, check the overlap report printed at the end, commit, push, and add a line to
  CHANGELOG below and to the change log in the project file "TECH2 sprint – state".
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

# ---------------------------------------------------------------------------
# CHANGELOG (newest first)
# 2026-12-11  v12: statuses 9.-10.12; 11.12 re-planned; two mocks (12.12, 14.12), 13.12 repair day.
# 2026-12-09  v11: statuses 6.-8.12; 9.12 re-planned from 12:00 (groupby starts).
# 2026-12-06  v10: 5.12 statuses; 6.12 re-planned from 12:15 (home, 12:15-16:00 + 18:30-20:30, videos).
# 2026-12-05  v8: 4.12 statuses; 5.12 re-planned from 09:50 (no training, ends 18:30).
# 2026-12-04  v7: 4.12 extra session 18:00-18:45 (functions head start); review 45 min, report 15 min.
# 2026-12-04  v6: D2 statuses; 4.12 re-planned from 10:45 (D2 B2/B3/test); 5.12 = functions, try/except,
#             Part 1 mini-mock, NumPy essentials (compressed). Back on the skeleton from 6.12.
# 2026-12-02  v4: D1 statuses from progress report; D2 warm-up/B2/B3/test adjusted.
# 2026-12-02  v3: training 13:30-15:00, dinner 16:30-17:15 (all days); afternoons re-laid out.
#             2.12 from 15:00 changed only (earlier blocks untouched).
# 2026-12-01  v2: 11.-14.12 = four mock exams (option A); depth + sparring in blocks; compendium in buffer.
# 2026-12-01  First version: skeleton D1-D14, fixed events, exam 16.12 (time TBC).
# ---------------------------------------------------------------------------

EXAM_DAY = date(2026, 12, 16)
EXAM_TIME = None          # e.g. ("09:00", "12:00") when known -> also move the mock blocks
REPO_PLAN = "Project file: TECH2 sprint – state"


@dataclass
class Ev:
    d: date
    slot: str             # stable id within the day, used in the UID
    start: str | None     # "HH:MM", None = all-day
    end: str | None
    title: str
    desc: str = ""
    kind: str = "TECH2"
    status: str = ""      # "", "done", "not done"


# ---------------------------------------------------------------------------
# Day frames
# ---------------------------------------------------------------------------
WARMUP_DESC = ("15 min. Write yesterday's key syntax from memory on a blank page, then check against the "
               "cheat sheet. Then 3-4 quick questions on earlier days' topics (from the work chat).")
TEST_DESC = ("Timed, closed book: cheat sheet only, no notes, no AI. Start on time. "
             "Includes 1-2 explain-why / predict-the-output questions. "
             "From day 4: always 1-2 core Python tasks + 1 item from the mistake log.")
REVIEW_DESC = ("Mark against the marking criteria in the state file. Every mistake -> one line in the mistake "
               "log (what, why, correct pattern). Redo every task that lost points.")
BUFFER_DESC = ("Finish what the blocks did not. Then: progress report (paste into the planner chat -> tomorrow's "
               "plan + next prompt) and the compendium file TECH2-compendium-DNN.md (upload it to the project).")


TRAIN = ("13:30", "15:00")
DINNER = ("16:30", "17:15")
BLOCKBUF_DESC = ("Finish what the blocks did not. If everything is done: extra sparring on today's weakest "
                 "concept.")


def training(d: date) -> Ev:
    return Ev(d, "gym", TRAIN[0], TRAIN[1], "Training", "", "Fixed")


def dinner(d: date) -> Ev:
    return Ev(d, "dinner", DINNER[0], DINNER[1], "Dinner", "", "Fixed")


def pm_weekday(d: date, test: str) -> list[Ev]:
    """Weekday afternoon: training, test, buffer, dinner, review, report."""
    return [
        training(d),
        Ev(d, "test", "15:00", "16:00", f"Daily test – {test}", TEST_DESC),
        Ev(d, "buffer", "16:00", "16:30", "Buffer: finish unfinished block work", BLOCKBUF_DESC),
        dinner(d),
        Ev(d, "review", "17:15", "18:15", "Test review + mistake log", REVIEW_DESC),
        Ev(d, "report", "18:15", "19:00", "Progress report + compendium", BUFFER_DESC),
    ]


def weekday(d: date, b1: tuple, b2: tuple, b3: tuple, test: str, warmup: str = "Warm-up: recall") -> list[Ev]:
    return [
        Ev(d, "warmup", "06:45", "07:00", warmup, WARMUP_DESC),
        Ev(d, "b1", "07:00", "09:15", b1[0], b1[1]),
        Ev(d, "b2", "09:15", "11:30", b2[0], b2[1]),
        Ev(d, "lunch", "11:30", "12:00", "Lunch", "", "Fixed"),
        Ev(d, "b3", "12:00", "13:30", b3[0], b3[1]),
    ] + pm_weekday(d, test)


def weekend(d: date, b1: tuple, b2: tuple, test: str, sunday: bool) -> list[Ev]:
    evs = [
        Ev(d, "warmup", "06:45", "07:00", "Warm-up: recall", WARMUP_DESC),
        Ev(d, "b1", "07:00", "09:00", b1[0], b1[1]),
        Ev(d, "b2", "09:00", "10:30", b2[0], b2[1]),
        Ev(d, "test", "10:30", "11:30", f"Daily test – {test}", TEST_DESC),
        Ev(d, "lunch", "11:30", "12:00", "Lunch", "", "Fixed"),
        Ev(d, "review", "12:00", "13:00", "Test review + mistake log", REVIEW_DESC),
        Ev(d, "buffer", "13:00", "13:30", "Buffer: finish unfinished block work", BLOCKBUF_DESC),
        training(d),
        Ev(d, "b3", "15:00", "16:00", "Block 3: consolidation – redo lost test tasks + sparring on weak spots",
           "No new topic. Redo every test task that lost points, from blank; then sparring on the weakest concept."),
        Ev(d, "report", "16:00", "16:30", "Progress report + compendium + tomorrow's plan",
           BUFFER_DESC + " Study day ends at dinner."),
        dinner(d),
    ]
    if sunday:
        evs.append(Ev(d, "clean", "18:00", "19:00", "Cleaning", "", "Fixed"))
    return evs


def mock(d: date, n: int, weekend_day: bool, sunday: bool = False, next_mock: bool = True) -> list[Ev]:
    mdesc = (f"Mock exam {n}: 3 hours, exam conditions as in Schoolyear: VS Code + Jupyter, cheat sheet only, "
             "no notes, no internet, no AI. Phone away. Files come from the mock chat opened the evening before; "
             "do not open them before 07:00. Move to the real exam clock time once it is known.")
    nxt_t = " + open next mock chat" if next_mock else ""
    nxt_d = " Open the next mock chat and get the files (do not open them)." if next_mock else ""
    evs = [
        Ev(d, "warmup", "06:45", "07:00", "Set up mock: files, cheat sheet, phone away", ""),
        Ev(d, "mock", "07:00", "10:00", f"MOCK EXAM {n} (3 h)", mdesc),
        Ev(d, "mockreview", "10:00", "11:30", f"Mock {n}: marking + review",
           "Mark strictly (criteria in the state file). Every lost point -> mistake log."),
        Ev(d, "lunch", "11:30", "12:00", "Lunch", "", "Fixed"),
        Ev(d, "repair1", "12:00", "13:30", f"Repair from mock {n}: worst topic",
           "Targeted material + problem set on the weakest topic from the mock."),
        training(d),
    ]
    if weekend_day:
        evs += [
            Ev(d, "repair2", "15:00", "16:00", f"Repair from mock {n}: second topic", ""),
            Ev(d, "report", "16:00", "16:30", "Progress report + compendium" + nxt_t,
               BUFFER_DESC + nxt_d + " Study day ends at dinner."),
            dinner(d),
        ]
        if sunday:
            evs.append(Ev(d, "clean", "18:00", "19:00", "Cleaning", "", "Fixed"))
    else:
        evs += [
            Ev(d, "repair2", "15:00", "16:30", f"Repair from mock {n}: second topic", ""),
            dinner(d),
            Ev(d, "redo", "17:15", "18:15", f"Redo the tasks lost in mock {n} from blank", ""),
            Ev(d, "report", "18:15", "19:00", "Progress report + compendium" + nxt_t, BUFFER_DESC + nxt_d),
        ]
    return evs


# ---------------------------------------------------------------------------
# The 2-week skeleton (titles = topic + goal; daily detail is set the evening before)
# ---------------------------------------------------------------------------
P1 = "Material: Part 1 repo isabelhovdahl/TECH2"
P2 = "Material: Part 2 repo richardfoltyn/TECH2-H26"
PS = ("Goal by block end: 'how Python reads it' section understood, sparring done (explain it, get tested on "
      "edge cases), problem set (5-7 tasks) done.")


def build() -> list[Ev]:
    E: list[Ev] = []

    # D1 Wed 2.12 – core Python I
    d = date(2026, 12, 2)
    day = weekday(d,
                  ("Core Python 1: types, variables, conversion, f-strings",
                   f"{P1} – lecture 01 python basics, workshop week02. {PS}"),
                  ("Core Python 2: strings + string methods, lists, indexing/slicing, help()/dir()",
                   f"{P1} – lecture 01/03. 20 min on help() and dir(). {PS}"),
                  ("Core Python 3: dictionaries, tuples, in",
                   f"{P1} – lectures 02-03, workshops week03-04. {PS}"),
                  "core Python: types, strings, lists, dicts")
    day[0] = Ev(d, "warmup", "06:45", "07:30", "COLD CHECK (45 min, no prep)",
                "Diagnostic only, not graded. Mostly core Python + 3-4 basic pandas tasks. Send to the work "
                "chat at 07:30 for marking; blocks 2-3 are adjusted from the result.")
    day[1] = Ev(d, "b1", "07:30", "09:15", day[1].title, day[1].desc, status="partly done")
    day[2].status = "not done – merged into B3"
    day[4].status = "done, shortened"
    # Changed 2.12 at 15:04 (new training/dinner times arrived mid-day): today's test goes after dinner.
    E += day[:5] + [
        training(d),
        Ev(d, "buffer", "15:00", "16:30", "Catch-up: finish blocks 1-3", BLOCKBUF_DESC),
        dinner(d),
        Ev(d, "test", "17:15", "18:15", "Daily test – core Python: types, strings, lists, dicts", TEST_DESC),
        Ev(d, "review", "18:15", "19:00", "Test review + progress report + compendium",
           REVIEW_DESC + " " + BUFFER_DESC),
    ]

    # D2 Thu 3.12 – decisions + loops
    E += weekday(date(2026, 12, 3),
                 ("Decisions: if/elif/else, comparisons, and/or/not",
                  f"{P1} – lecture 02, workshop week03. Incl. the `a and b == x` precedence trap. {PS}"),
                 ("Loops: for, range, while, break, accumulating + counting into a dict",
                  f"{P1} – lecture 03, workshop week04. {PS}"),
                 ("Loops over lists and dicts + list comprehensions + list vs tuple vs set",
                  f"{P1} – lecture 03, workshop week04. List/tuple/set moved from D1. {PS}"),
                 "decisions + loops + strings repair",
                 warmup="Warm-up: strings repair first (D1 < 70 %)")
    for ev in E:
        if ev.d == date(2026, 12, 3):
            if ev.slot == "b1":
                ev.status = "partly done – finished 4.12 morning"
            elif ev.slot in ("b2", "b3", "test"):
                ev.status = "not done – moved to 4.12"

    # D3 Fri 4.12 – re-planned at 10:39: morning went to D2 B1; D2 B2/B3/test today; functions -> 5.12
    d = date(2026, 12, 4)
    E += [
        Ev(d, "warmup", "06:45", "07:00", "Warm-up: recall", WARMUP_DESC),
        Ev(d, "b1", "07:00", "09:15", "Functions: def, parameters, defaults, return vs print, scope",
           f"{P1} – lecture 04, workshop week05.", status="not done – D2 B1 finished instead; moved to 5.12"),
        Ev(d, "b2", "09:15", "10:45", "Modules + imports (math, random), try/except",
           f"{P1} – lectures 04-05.", status="not done – moved to 5.12"),
        Ev(d, "b2b", "10:45", "11:30", "D2 Block 2: loops – for, range, while, break, accumulating, counting into a dict",
           f"{P1} – lecture 03, workshop week04. {PS}"),
        Ev(d, "lunch", "11:30", "12:00", "Lunch", "", "Fixed"),
        Ev(d, "b3", "12:00", "13:30",
           "Loops (finish) + D2 Block 3 compact: comprehensions, list vs tuple vs set (20 min)",
           f"{P1} – lecture 03, workshop week04. Problem set: 4-5 tasks. {PS}",
           status="done – finished 5.12 morning"),
        training(d),
        Ev(d, "test", "15:00", "16:00", "Daily test – decisions + loops + comprehensions + repair items", TEST_DESC,
           status="not done – folded into 5.12 mini-mock"),
        Ev(d, "buffer", "16:00", "16:30", "Buffer: finish loops + comprehensions", BLOCKBUF_DESC),
        dinner(d),
        Ev(d, "review", "17:15", "18:00", "Test review + mistake log (45 min)", REVIEW_DESC, status="not done"),
        Ev(d, "extra", "18:00", "18:45", "Extra session: head start on functions – def, parameters, return vs print",
           f"{P1} – lecture 04. Added 4.12 to catch up; 5.12 Block 1 continues from here (defaults, scope). {PS}",
           status="not done – functions start 5.12"),
        Ev(d, "report", "18:45", "19:00", "Progress report + compendium", BUFFER_DESC),
    ]

    # D4 Sat 5.12 – re-planned 09:46: morning went to finishing D3 B3; no training today; day ends 18:30
    d = date(2026, 12, 5)
    E += [
        Ev(d, "warmup", "06:45", "07:00", "Warm-up: recall", WARMUP_DESC),
        Ev(d, "b1", "07:00", "09:00", "Functions: def, parameters, defaults, return vs print, scope",
           f"{P1} – lecture 04.", status="not done – D3 Block 3 finished instead; functions 10:00"),
        Ev(d, "warmup2", "09:50", "10:00", "Warm-up: error types – syntax vs runtime (repair)",
           "For 5-6 lines: syntax error or runtime error (and which)? Test: can the characters be read at all?"),
        Ev(d, "b1b", "10:00", "11:30", "Block 1: functions – def, parameters, defaults, return vs print, scope",
           f"{P1} – lecture 04, workshop week05. Incl. D1 B1 P6. Problem set 5 tasks (~50 min). {PS}"),
        Ev(d, "lunch", "11:30", "12:00", "Lunch", "", "Fixed"),
        Ev(d, "b2", "12:00", "13:15", "Block 2: try/except + modules (math, random) + error types",
           f"{P1} – lectures 04-05. Problem set 4 tasks. {PS}", status="not done – try/except folded into 6.12"),
        Ev(d, "test", "13:15", "14:15", "Daily test – Part 1 mini-mock (starts on time)",
           TEST_DESC + " Covers decisions, loops, comprehensions, dicts, functions, try/except + repair items."),
        Ev(d, "review", "14:15", "15:00", "Test review + mistake log", REVIEW_DESC),
        Ev(d, "b3", "15:00", "16:30",
           "Block 3: NumPy essentials – array, arange/linspace, shape, indexing, vectorised ops, masks, where, sum/mean/argmax",
           f"{P2} – week 40. Only what pandas builds on. {PS}", status="done – finished 6.12 ~12:00"),
        dinner(d),
        Ev(d, "extra", "17:15", "18:00", "Block 4: finish NumPy set; then pandas head start (read_csv, DataFrame vs Series)",
           f"{P2} – week 41.", status="not done"),
        Ev(d, "report", "18:00", "18:30", "Progress report + compendium", BUFFER_DESC),
    ]

    # D5 Sun 6.12 – re-planned 12:11: morning went to finishing D4 NumPy; Stig works at home 12:15-16:00
    # and 18:30-20:30; training + dinner 16:00-18:30; cleaning cleared.
    d = date(2026, 12, 6)
    VID = "Video segment: watch and code along on the second monitor; then the problem set. "
    E += [
        Ev(d, "warmup", "06:45", "07:00", "Warm-up: recall", WARMUP_DESC, status="not done"),
        Ev(d, "b1", "07:00", "09:00", "pandas 1: read_csv, Series/DataFrame, loc/iloc",
           f"{P2} – week 41.", status="not done – D4 NumPy finished instead; moved to 12:50"),
        Ev(d, "b2", "09:00", "10:30", "pandas 2: filtering, new columns, sorting, missing values",
           f"{P2} – week 41.", status="not done – moved to 14:20"),
        Ev(d, "test_am", "10:30", "11:30", "Daily test – pandas basics", TEST_DESC, status="not done – moved to 18:30"),
        Ev(d, "warmup2", "12:15", "12:35", "Warm-up: conditions from words + fix-its (.items(), split unpack, mutation)",
           "4 conditions from words (at least / under / more than / at most) + 3 fix-its."),
        Ev(d, "redo", "12:35", "12:50", "Redo D4 test T4 (top city) + T5(c) from blank", "5-7 min each, then check."),
        Ev(d, "b1b", "12:50", "14:20",
           "Block 1: pandas 1 – read_csv (sep, usecols), Series vs DataFrame, head/info/describe, columns, loc/iloc",
           VID + f"{P2} – week 41. Videos: Data School 'How do I read a tabular data file into pandas?' and "
           f"'How do I select multiple rows and columns from a pandas DataFrame?'. {PS}"),
        Ev(d, "b2b", "14:20", "15:50",
           "Block 2: pandas 2 – filtering (masks, &, |, isin), new columns, sort_values, value_counts, missing values",
           VID + f"{P2} – week 41. Video: Data School 'How do I apply multiple filter criteria to a pandas "
           f"DataFrame?'. Returns-new vs inplace (builds on mutation vs rebinding). Incl. 1 try/except task. {PS}"),
        Ev(d, "buffer", "15:50", "16:00", "Buffer: save, note where you stopped", BLOCKBUF_DESC),
        Ev(d, "gym", "16:00", "18:30", "Training + dinner", "", "Fixed"),
        Ev(d, "test", "18:30", "19:30", "Daily test – pandas basics + NumPy + core Python + try/except",
           TEST_DESC + " Incl. 1 exact-output task and boundary words (at least/under)."),
        Ev(d, "review", "19:30", "20:10", "Test review + redo lost tasks from blank", REVIEW_DESC),
        Ev(d, "report", "20:10", "20:30", "Progress report + compendium", BUFFER_DESC),
    ]

    # D6 Mon 7.12 – pandas II + plotting
    E += weekday(date(2026, 12, 7),
                 ("pandas 3: .str methods, astype, rename/drop, set_index/reset_index",
                  f"{P2} – weeks 41-42. {PS}"),
                 ("Plotting 1: matplotlib plot, fig/ax with subplots, title/labels/legend",
                  f"{P2} – week 42. {PS}"),
                 ("Plotting 2: bar/barh/scatter/hist, DataFrame.plot, panels with shared axes",
                  f"{P2} – week 42. {PS}"),
                 "pandas + plotting")

    # D7 Tue 8.12 – grouping and aggregation
    E += weekday(date(2026, 12, 8),
                 ("Groupby 1: groupby + size/count/sum/mean, several keys",
                  f"{P2} – week 43. {PS}"),
                 ("Groupby 2: agg, unstack/pivot, crosstab, transform",
                  f"{P2} – week 43. {PS}"),
                 ("Groupby 3: shares in percent, periods, top-n per group",
                  f"{P2} – week 43 + home exam tasks 2-4 (scaled down). {PS}"),
                 "grouping + aggregation")

    # D8 Wed 9.12 – re-planned 11:50: morning went to D6 B1 (cleaning); groupby starts now
    d = date(2026, 12, 9)
    E += [
        Ev(d, "warmup", "06:45", "07:00", "Warm-up: recall", WARMUP_DESC),
        Ev(d, "b1", "07:00", "08:30", "Concatenating: concat (axis, ignore_index, keys)",
           f"{P2} – week 44.", status="not done – pandas 3 (cleaning) done 09:55-11:20 instead"),
        Ev(d, "budprep", "08:30", "09:00", "To the BUD1 exam room", "", "Fixed"),
        Ev(d, "bud1", "09:00", "12:00", "BUD1 exam (hand in blank)", "", "Fixed"),
        Ev(d, "redo", "12:00", "12:30", "Redo D5 B2 lost tasks from blank (Q2, Q4(b)(c), Q6)", ""),
        Ev(d, "b2", "12:30", "13:30", "groupby 1: size/count/sum/mean, several keys (+ video)",
           f"{P2} – week 43. Video: Data School 'How do I use the groupby method in pandas?'. 4 tasks. {PS}"),
        training(d),
        Ev(d, "test", "15:00", "16:00", "Daily test – pandas 1-3 + groupby 1 + function(df, param) pattern", TEST_DESC),
        Ev(d, "drill", "16:00", "16:30", "Pattern drill: the 10 core pandas patterns from blank", ""),
        dinner(d),
        Ev(d, "review", "17:15", "18:00", "Test review + redo lost tasks", REVIEW_DESC),
        Ev(d, "b3", "18:00", "18:45", "groupby 2: agg, unstack, shares in percent",
           f"{P2} – week 43. {PS}"),
        Ev(d, "report", "18:45", "19:00", "Progress report + compendium", BUFFER_DESC),
    ]

    # D9 Thu 10.12 – integration, 90-min Part 2 mini-mock
    d = date(2026, 12, 10)
    day = weekday(d,
                  ("Pipeline: read -> clean -> merge -> groupby -> plot (workshop style)",
                   f"{P2} – weeks 41-44. {PS}"),
                  ("Functions around pandas steps (home exam task 5 style)",
                   "Write functions with parameters (category, period, n) that return DataFrames. " + PS),
                  ("Part 2 workshops: redo from blank",
                   "Cheat sheet only. Goal: every exercise solved without looking at solutions."),
                  "Part 2 mini-mock (90 min)")
    E += day[:5] + [
        training(d),
        Ev(d, "test", "15:00", "16:30", "Daily test – Part 2 mini-mock (90 min)", TEST_DESC),
        dinner(d),
        Ev(d, "review", "17:15", "18:15", "Mini-mock review + mistake log", REVIEW_DESC),
        Ev(d, "report", "18:15", "19:00", "Progress report + compendium + open mock 1 chat",
           BUFFER_DESC + " Open the mock 1 chat and get the files (do not open them)."),
    ]

    # D10 Fri 11.12 – re-planned 08:45 (10.12 lost; option A: two mocks, decided by planner 11.12)
    d = date(2026, 12, 11)
    E += [
        Ev(d, "warmup", "08:50", "09:10", "Warm-up: function(df, param) – one value == vs list isin; groupby -> reset_index", ""),
        Ev(d, "test", "09:10", "10:10", "Timed test: the unused D08 test (60 min)", TEST_DESC),
        Ev(d, "b1", "10:10", "11:30", "merge + concat (how, on, keys; check row counts)",
           f"{P2} – week 44. Video: search YouTube for Data School 'How to merge DataFrames in pandas'. 4 tasks. {PS}"),
        Ev(d, "lunch", "11:30", "12:00", "Lunch", "", "Fixed"),
        Ev(d, "b2", "12:00", "13:30", "Plotting essentials: fig/ax, plot/bar/barh, title/labels/legend, 2 panels",
           f"{P2} – week 42. Video: search YouTube for Corey Schafer 'Matplotlib Tutorial (Part 1)'. 4 tasks. {PS}"),
        training(d),
        Ev(d, "review", "15:00", "16:00", "Test review + redo lost tasks from blank", REVIEW_DESC),
        Ev(d, "drill", "16:00", "16:30", "Pattern drill: the 10 core pandas patterns from blank", ""),
        dinner(d),
        Ev(d, "minimock", "17:15", "18:45", "Part 2 mini-mock (90 min): read -> clean -> merge -> groupby -> plot + function(df, param)",
           TEST_DESC),
        Ev(d, "report", "18:45", "19:00", "Progress report + compendium + open mock 1 chat",
           BUFFER_DESC + " Open the mock 1 chat and get the files (do not open them)."),
    ]

    # D11 Sat 12.12 – mock 1
    E += mock(date(2026, 12, 12), 1, weekend_day=True)

    # D12 Sun 13.12 – repair day (no mock)
    d = date(2026, 12, 13)
    day = weekend(d,
                  ("Repair 1: worst topic from mock 1 (write from blank)", "Set from the mock 1 review."),
                  ("Repair 2: second topic from mock 1 + pattern drill", "Set from the mock 1 review."),
                  "timed test on mock 1 weak spots", sunday=True)
    for ev in day:
        if ev.slot == "report":
            ev.title = "Progress report + compendium + open mock 2 chat"
            ev.desc = BUFFER_DESC + " Open the mock 2 chat and get the files (do not open them)."
    E += day

    # D13 Mon 14.12 – mock 2
    E += mock(date(2026, 12, 14), 2, weekend_day=False, next_mock=False)

    # D14 Tue 15.12 – light day
    d = date(2026, 12, 15)
    E += [
        Ev(d, "warmup", "06:45", "07:00", "Warm-up: recall", WARMUP_DESC),
        Ev(d, "b1", "07:00", "09:15", "Rapid recall: Part 1 (core Python)", "Short tasks, high tempo. No new material."),
        Ev(d, "b2", "09:15", "11:30", "Rapid recall: Part 2 (pandas, groupby, merge, plotting)",
           "Short tasks, high tempo. No new material."),
        Ev(d, "lunch", "11:30", "12:00", "Lunch", "", "Fixed"),
        Ev(d, "b3", "12:00", "13:30", "Mistake log: final pass", "Redo every logged mistake once, from blank."),
        training(d),
        Ev(d, "test", "15:00", "15:45", "Short mixed test (45 min)", TEST_DESC),
        Ev(d, "review", "15:45", "16:30", "Review – light", ""),
        dinner(d),
        Ev(d, "compendium", "17:15", "18:15", "Compendium: final read-through", "Read, don't drill."),
        Ev(d, "examprep", "18:15", "19:00", "Exam prep: Schoolyear laptop check, charger, cheat sheet",
           "Run the Schoolyear Laptop Check. Pack charger. Early night."),
    ]

    # Statuses from progress reports (days that are over)
    STATUS = {
        (date(2026, 12, 6), "b1b"): "done 8.12",
        (date(2026, 12, 6), "b2b"): "partly done 8.12",
        (date(2026, 12, 6), "test"): "not done",
        (date(2026, 12, 7), "b1"): "not done",
        (date(2026, 12, 7), "b2"): "not done",
        (date(2026, 12, 7), "b3"): "not done",
        (date(2026, 12, 7), "test"): "not done",
        (date(2026, 12, 8), "b1"): "not done – D5 pandas 1-2 done instead",
        (date(2026, 12, 8), "b2"): "not done – D5 pandas 1-2 done instead",
        (date(2026, 12, 8), "b3"): "not done",
        (date(2026, 12, 8), "test"): "not done",
        (date(2026, 12, 9), "b2"): "done 14:00-16:06 (60 %)",
        (date(2026, 12, 9), "test"): "not done – taken 11.12",
        (date(2026, 12, 9), "drill"): "not done",
        (date(2026, 12, 9), "review"): "not done",
        (date(2026, 12, 9), "b3"): "done 11.12 morning (92 %)",
        (date(2026, 12, 10), "b1"): "not done",
        (date(2026, 12, 10), "b2"): "not done",
        (date(2026, 12, 10), "b3"): "not done",
        (date(2026, 12, 10), "test"): "not done",
    }
    for ev in E:
        if (ev.d, ev.slot) in STATUS:
            ev.status = STATUS[(ev.d, ev.slot)]

    # Exam
    if EXAM_TIME:
        E.append(Ev(EXAM_DAY, "exam", EXAM_TIME[0], EXAM_TIME[1], "TECH2 EXAM (3 h, Schoolyear)", "", "Exam"))
    else:
        E.append(Ev(EXAM_DAY, "exam", None, None, "TECH2 EXAM (3 h, Schoolyear) – time TBC",
                    "3-hour digital school exam, 70 %. Time not yet known.", "Exam"))
    return E


# ---------------------------------------------------------------------------
# iCalendar output (same conventions as the retired Grindeplan feed)
# ---------------------------------------------------------------------------
VTIMEZONE = """BEGIN:VTIMEZONE
TZID:Europe/Oslo
X-LIC-LOCATION:Europe/Oslo
BEGIN:DAYLIGHT
TZOFFSETFROM:+0100
TZOFFSETTO:+0200
TZNAME:CEST
DTSTART:19700329T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:+0200
TZOFFSETTO:+0100
TZNAME:CET
DTSTART:19701025T030000
RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU
END:STANDARD
END:VTIMEZONE"""


def esc(s: str) -> str:
    s = s.replace(" - ", " – ")
    return (s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n"))


def fold(line: str) -> list[str]:
    out, cur, n = [], "", 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        if n + b > 75:
            out.append(cur)
            cur, n = " " + ch, 1 + b
        else:
            cur += ch
            n += b
    out.append(cur)
    return out


def to_ics(events: list[Ev]) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//TECH2 sprint//2026//EN", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", "X-WR-CALNAME:TECH2 sprint", "X-WR-TIMEZONE:Europe/Oslo",
             "X-WR-CALDESC:TECH2 exam sprint 2.12.-16.12.2026. Generated by tech2/build_tech2.py.",
             "REFRESH-INTERVAL;VALUE=DURATION:PT1H", "X-PUBLISHED-TTL:PT1H"]
    lines += VTIMEZONE.split("\n")
    for e in events:
        title = e.title + (f" [{e.status.upper()}]" if e.status else "")
        lines.append("BEGIN:VEVENT")
        lines.append(f"UID:{e.d:%Y%m%d}-{e.slot}@tech2-sprint")
        lines.append(f"DTSTAMP:{stamp}")
        if e.start is None:
            lines.append(f"DTSTART;VALUE=DATE:{e.d:%Y%m%d}")
            lines.append(f"DTEND;VALUE=DATE:{e.d + timedelta(days=1):%Y%m%d}")
            lines.append("TRANSP:TRANSPARENT")
        else:
            lines.append(f"DTSTART;TZID=Europe/Oslo:{e.d:%Y%m%d}T{e.start.replace(':', '')}00")
            lines.append(f"DTEND;TZID=Europe/Oslo:{e.d:%Y%m%d}T{e.end.replace(':', '')}00")
            lines.append("TRANSP:OPAQUE")
        lines.append(f"SUMMARY:{esc(title)}")
        if e.desc:
            lines.append(f"DESCRIPTION:{esc(e.desc)}")
        lines.append(f"CATEGORIES:{esc(e.kind)}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    out: list[str] = []
    for ln in lines:
        out += fold(ln)
    return "\r\n".join(out) + "\r\n"


def check(events: list[Ev]) -> list[str]:
    """Overlaps, duplicate UIDs, end before start, weekend days past 17:00 (except cleaning)."""
    problems, seen = [], set()

    def m(t):
        return int(t[:2]) * 60 + int(t[3:])

    for e in events:
        uid = f"{e.d}-{e.slot}"
        if uid in seen:
            problems.append(f"duplicate slot {uid}")
        seen.add(uid)
        if e.start and m(e.end) <= m(e.start):
            problems.append(f"end before start: {e.d} {e.title}")
        if (e.start and e.d.weekday() >= 5 and e.d not in (date(2026, 12, 5), date(2026, 12, 6))
                and e.slot not in ("clean", "dinner") and m(e.end) > m("17:00")):
            problems.append(f"weekend past 17:00: {e.d} {e.title}")
    timed = sorted((e for e in events if e.start), key=lambda e: (e.d, e.start))
    for a, b in zip(timed, timed[1:]):
        if a.d == b.d and m(b.start) < m(a.end):
            problems.append(f"overlap {a.d}: {a.start}-{a.end} {a.title} / {b.start}-{b.end} {b.title}")
    return problems


if __name__ == "__main__":
    evs = build()
    with open("tech2-sprint.ics", "w", encoding="utf-8", newline="") as f:
        f.write(to_ics(evs))
    probs = check(evs)
    print(f"{len(evs)} events written to tech2-sprint.ics")
    print("Checks:", "OK" if not probs else "\n  " + "\n  ".join(probs))
