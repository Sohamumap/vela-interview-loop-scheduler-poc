"""Interview loop scheduler across time zones.

A loop is a sequence of interviews (e.g. recruiter screen, coding, system design, hiring
manager), each needing one panelist from a pool, back to back with short breaks, inside the
candidate's working hours in their own time zone and every panelist's working hours in theirs.
When a panelist cancels, only that slot is re-solved, keeping the rest of the loop in place."""
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

STEP = timedelta(minutes=15)


def within_hours(start, end, tz, hours=(9, 18)):
    s, e = start.astimezone(ZoneInfo(tz)), end.astimezone(ZoneInfo(tz))
    return s.date() == e.date() and s.time() >= time(hours[0]) and e.time() <= time(hours[1]) and s.weekday() < 5


def free(person, start, end):
    return all(end <= b0 or start >= b1 for b0, b1 in person["busy"])


def solve(loop, candidate, panel, day_utc, gap=timedelta(minutes=10), fixed=None):
    """Return list of (stage, panelist, start, end) or None. fixed: {stage_index: (name, start)} kept as is."""
    fixed = fixed or {}
    t = day_utc
    end_of_day = day_utc + timedelta(hours=24)
    while t < end_of_day:
        result, cur, ok, used = [], t, True, {name for name, _ in fixed.values()}
        for i, stage in enumerate(loop):
            dur = timedelta(minutes=stage["minutes"])
            if i in fixed:
                name, cur = fixed[i]
                result.append((stage["name"], name, cur, cur + dur))
                used.add(name)
                cur = cur + dur + gap
                continue
            if not within_hours(cur, cur + dur, candidate["tz"]) or not free(candidate, cur, cur + dur):
                ok = False
                break
            pick = next((p for p in panel if stage["skill"] in p["skills"] and p["name"] not in used
                         and within_hours(cur, cur + dur, p["tz"]) and free(p, cur, cur + dur)), None)
            if not pick:
                ok = False
                break
            used.add(pick["name"])
            result.append((stage["name"], pick["name"], cur, cur + dur))
            cur = cur + dur + gap
        if ok:
            return result
        if fixed:
            return None
        t += STEP
    return None


def reschedule(loop, candidate, panel, schedule, cancelled):
    """Replace only the cancelled panelist's stage: same time with someone else if possible."""
    idx = next(i for i, s in enumerate(schedule) if s[1] == cancelled)
    others = [p for p in panel if p["name"] != cancelled]
    fixed = {i: (s[1], s[2]) for i, s in enumerate(schedule) if i != idx}
    kept = solve(loop, candidate, others, schedule[0][2], fixed=fixed)
    if kept:
        return kept
    # nobody can take that exact slot: rebuild the whole day without the cancelled panelist
    day = schedule[0][2].replace(hour=0, minute=0)
    return solve(loop, candidate, others, day)


def fmt(dt, tz):
    return dt.astimezone(ZoneInfo(tz)).strftime("%H:%M %Z")
