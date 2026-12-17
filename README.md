# Time-zone aware interview loop scheduler

**An independent proof of concept for Vela, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Vela. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Vela uses AI to handle interview scheduling for recruiting teams, including multi-interviewer loops.

## The problem I think you face

A four-stage loop with a candidate in Bengaluru and interviewers in London, Berlin and Dublin is a small puzzle every time: each stage needs someone with the right skill, everyone has to be inside their own working hours, nobody can do two stages, and the stages should run back to back. When one interviewer cancels, coordinators often rebuild the whole day and send the candidate a new set of times.

## What this proof of concept does

- Searches start times in 15-minute steps for a back-to-back loop with 10-minute breaks.
- Checks each stage against the candidate's and the panelist's working hours in their own time zones, plus their busy blocks.
- Assigns a different qualified panelist to each stage.
- On a cancellation, keeps every other stage fixed and only finds a replacement for the cancelled slot.

## How it works

```mermaid
flowchart TD
    R[Loop stages + candidate + panel pool] --> T[Try a start time]
    T --> S[Next stage]
    S --> H{Inside candidate hours and free?}
    H -->|no| N[Next start time +15 min]
    H -->|yes| P{Qualified panelist free, in their hours, not used yet?}
    P -->|no| N
    P -->|yes| A[Assign, add 10 min gap]
    A --> M{More stages?}
    M -->|yes| S
    M -->|no| OK[Loop scheduled]
    N --> T
    OK --> C{Panelist cancels?}
    C -->|yes| F[Fix other stages, re-solve only that slot]
```

## Architecture

```mermaid
flowchart LR
    CAL[(Interviewer calendars)] --> SOL[scheduler.solve]
    ATS[ATS: loop template + candidate] --> SOL
    SOL --> INV[Invites]
    CAN[Cancellation] --> RS[scheduler.reschedule]
    RS --> INV
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
Loop:
  Recruiter screen  Sam   candidate 14:30 IST-15:00 IST   UTC 09:00
  Coding            Ravi  candidate 15:10 IST-16:10 IST   UTC 09:40
  System design     Lena  candidate 16:20 IST-17:05 IST   UTC 10:50
  Hiring manager    Maya  candidate 17:15 IST-17:45 IST   UTC 11:45

Lena cancels. Rescheduled. Candidate keeps the same times; panelists are reshuffled only where needed:
  Recruiter screen  Sam   candidate 14:30 IST-15:00 IST   UTC 09:00
  Coding            Ravi  candidate 15:10 IST-16:10 IST   UTC 09:40
  System design     Maya  candidate 16:20 IST-17:05 IST   UTC 10:50
  Hiring manager    Tom   candidate 17:15 IST-17:45 IST   UTC 11:45
```

## What's in the repo

| File | What it does |
|---|---|
| `scheduler.py` | Loop solver, hour checks and partial reschedule |
| `demo.py` | Schedules a four-stage loop across four time zones and handles a cancellation |
| `tests/` | Tests for hours, busy blocks, reschedule and no-solution cases |

## What I inferred, and the limits

I inferred this from Vela's public description of AI interview scheduling. I don't know how you rank candidate slots or panelist load; this search is greedy and stops at the first loop that fits.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
