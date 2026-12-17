from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from scheduler import solve, reschedule, within_hours
U = ZoneInfo("UTC")
d = lambda h, m=0: datetime(2026, 12, 17, h, m, tzinfo=U)  # a Thursday
C = {"tz": "Asia/Kolkata", "busy": []}
P = [{"name": "A", "tz": "Europe/London", "skills": ["x"], "busy": []},
     {"name": "B", "tz": "Europe/London", "skills": ["y"], "busy": []},
     {"name": "C", "tz": "Europe/London", "skills": ["y"], "busy": []}]
L = [{"name": "s1", "skill": "x", "minutes": 30}, {"name": "s2", "skill": "y", "minutes": 30}]

def test_hours_respected_for_everyone():
    s = solve(L, C, P, d(0))
    for _, who, a, b in s:
        assert within_hours(a, b, "Asia/Kolkata") and within_hours(a, b, "Europe/London")

def test_busy_respected():
    busy_a = [dict(P[0], busy=[(d(9), d(10))])] + P[1:]
    s = solve(L, C, busy_a, d(0))
    assert s[0][2] >= d(10) or s[0][3] <= d(9)

def test_reschedule_keeps_other_slots():
    s = solve(L, C, P, d(0))
    r = reschedule(L, C, P, s, s[1][1])
    assert r[0] == s[0] and r[1][1] != s[1][1] and r[1][2] == s[1][2]

def test_impossible_returns_none():
    assert solve([{"name": "z", "skill": "nobody", "minutes": 30}], C, P, d(0)) is None

def test_reschedule_never_double_books():
    p = [dict(P[0], skills=["x", "y"]), P[1]]
    s = solve(L, C, p, d(0))
    r = reschedule(L, C, p + [dict(P[2], skills=["y"])], s, s[1][1])
    names = [x[1] for x in r]
    assert len(names) == len(set(names))
