from datetime import datetime
from zoneinfo import ZoneInfo
from scheduler import solve, reschedule, fmt
U = ZoneInfo("UTC")
d = lambda h, m=0: datetime(2026, 12, 17, h, m, tzinfo=U)
candidate = {"name": "Priya (candidate)", "tz": "Asia/Kolkata", "busy": [(d(6), d(7, 30))]}
panel = [
  {"name": "Sam", "tz": "Europe/London", "skills": ["screen"], "busy": []},
  {"name": "Lena", "tz": "Europe/Berlin", "skills": ["coding", "design"], "busy": [(d(9), d(10))]},
  {"name": "Ravi", "tz": "Asia/Kolkata", "skills": ["coding", "design"], "busy": []},
  {"name": "Maya", "tz": "Europe/London", "skills": ["design", "manager"], "busy": []},
  {"name": "Tom", "tz": "Europe/Dublin", "skills": ["manager"], "busy": []},
]
loop = [{"name": "Recruiter screen", "skill": "screen", "minutes": 30}, {"name": "Coding", "skill": "coding", "minutes": 60},
        {"name": "System design", "skill": "design", "minutes": 45}, {"name": "Hiring manager", "skill": "manager", "minutes": 30}]
s = solve(loop, candidate, panel, d(0))
def show(s):
    for stage, who, a, b in s:
        print(f"  {stage:17} {who:5} candidate {fmt(a, candidate['tz'])}-{fmt(b, candidate['tz'])}   UTC {a:%H:%M}")
print("Loop:"); show(s)
canc = s[2][1]
print(f"\n{canc} cancels. Rescheduled. Candidate keeps the same times; panelists are reshuffled only where needed:"); show(reschedule(loop, candidate, panel, s, canc))
