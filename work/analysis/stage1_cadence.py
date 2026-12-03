"""Chặng 1 · Quan sát nhịp tự nhiên từ data. Chỉ dùng thư viện chuẩn (máy chặn DLL pandas).
Chưa lọc test/UAT (việc của Chặng 2) — số ở đây chỉ để nhìn hình dạng nhịp.
Chạy: python stage1_cadence.py ../../data
"""
import csv, sys, statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta

D = sys.argv[1] if len(sys.argv) > 1 else "../../data"
WD = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]

def rows(f):
    with open(f"{D}/{f}", encoding="utf-8-sig", newline="") as fh:
        yield from csv.DictReader(fh)

def ts(s): return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")

lr = list(rows("01_learners.csv"))
ss = [dict(r, t=ts(r["thoi_diem_vn"])) for r in rows("02_app_sessions.csv")]
ve = [dict(r, t=ts(r["thoi_diem_vn"])) for r in rows("04_video_events.csv")]
ch = [dict(r, t=ts(r["thoi_diem_vn"])) for r in rows("05_tutor_chat.csv")]

print("== nhom_lop (top 25 / tổng", len(set(r["nhom_lop"] for r in lr)), "nhóm)")
for k, v in Counter(r["nhom_lop"] for r in lr).most_common(25): print(f"  {k!r}: {v}")
print("\n== 02 su_kien", dict(Counter(r["su_kien"] for r in ss)))
print("== 02 man_hinh", dict(Counter(r["man_hinh"] for r in ss if r["man_hinh"])))
print("== 04 su_kien", dict(Counter(r["su_kien"] for r in ve)))

def hb(h):
    return "0-5h" if h <= 5 else "6-11h" if h <= 11 else "12-13h" if h <= 13 else "14-17h" if h <= 17 else "18-21h" if h <= 21 else "22-23h"
for name, df in [("02 sessions", ss), ("04 video", ve), ("05 chat", ch)]:
    wd = defaultdict(set)
    for r in df: wd[WD[r["t"].weekday()]].add(r["ma_hv"])
    print(f"\n== {name}: người duy nhất theo thứ:", {k: len(wd[k]) for k in WD})
    c = Counter(hb(r["t"].hour) for r in df)
    print(f"   số dòng theo giờ:", {k: c[k] for k in ["0-5h", "6-11h", "12-13h", "14-17h", "18-21h", "22-23h"]})
    c2 = Counter(r["t"].hour for r in df)
    print("   theo từng giờ:", [c2[h] for h in range(24)])

act = [(r["ma_hv"], r["t"]) for r in ss + ve + ch]
daily = defaultdict(set)
for u, t in act: daily[t.date()].add(u)
print("\n== Người duy nhất/ngày (02+04+05), top 15")
for d, us in sorted(daily.items(), key=lambda x: -len(x[1]))[:15]: print(f"  {d} {WD[d.weekday()]}: {len(us)}")

# theo tuần lịch (T2-CN)
def wk(t): return (t.date() - timedelta(days=t.weekday()))
weekly = defaultdict(set)
for u, t in act: weekly[wk(t)].add(u)
print("\n== Người duy nhất/tuần (tuần bắt đầu T2)")
for w in sorted(weekly): print(f"  {w}: {len(weekly[w])}")

uw = defaultdict(set)
for u, t in act: uw[(u, wk(t))].add(t.date())
dpw = Counter(len(v) for v in uw.values())
n = sum(dpw.values())
print("\n== Số ngày hoạt động trong một tuần (người×tuần có hoạt động):", dict(sorted(dpw.items())))
print(f"   chỉ 1 ngày: {dpw[1]/n:.1%} | ≤2 ngày: {(dpw[1]+dpw[2])/n:.1%} | n={n}")

uweeks = defaultdict(set); udays = defaultdict(set)
for u, t in act: uweeks[u].add(wk(t)); udays[u].add(t.date())
wl = sorted(len(v) for v in uweeks.values()); dl = sorted(len(v) for v in udays.values())
print(f"\n== Người có hoạt động: {len(uweeks)} | số tuần/người: trung vị {statistics.median(wl)}, p75 {wl[int(.75*len(wl))]}, p90 {wl[int(.9*len(wl))]}")
print(f"   số ngày/người: trung vị {statistics.median(dl)}, p75 {dl[int(.75*len(dl))]}, p90 {dl[int(.9*len(dl))]}; chỉ 1 ngày: {sum(1 for x in dl if x==1)/len(dl):.1%}")

# Nội dung ngày học N được mở khi nào
vo = [r for r in ve if r["su_kien"] == "video_opened"]
by = defaultdict(list)
for r in vo: by[int(r["ngay_hoc"])].append(r)
print("\n== video_opened theo ngay_hoc: người | ngày đầu | ngày đỉnh (người) | % người mở trong ±1 ngày quanh đỉnh | % người mở trong 7 ngày từ ngày đầu | trải trên bao nhiêu ngày")
for n_ in sorted(by):
    rs = by[n_]
    users = set(r["ma_hv"] for r in rs)
    pd_ = defaultdict(set)
    for r in rs: pd_[r["t"].date()].add(r["ma_hv"])
    peak = max(pd_, key=lambda d: len(pd_[d]))
    first = min(pd_)
    near = set().union(*[pd_[d] for d in pd_ if abs((d - peak).days) <= 1])
    wk1 = set().union(*[pd_[d] for d in pd_ if 0 <= (d - first).days < 7])
    print(f"  Ngày {n_:>2}: {len(users):>4} | {first} | {peak} {WD[peak.weekday()]} ({len(pd_[peak])}) | {len(near)/len(users):.0%} | {len(wk1)/len(users):.0%} | {len(pd_)}")

# Cùng một ngày lịch mở bao nhiêu ngay_hoc khác nhau
ud = defaultdict(set)
for r in vo: ud[(r["ma_hv"], r["t"].date())].add(r["ngay_hoc"])
c = Counter(len(v) for v in ud.values())
print("\n== Số ngay_hoc khác nhau mở trong cùng 1 ngày lịch (người×ngày):", dict(sorted(c.items())[:10]))

st = defaultdict(list)
for r in ss:
    if r["su_kien"] == "session_started": st[r["ma_hv"]].append(r["t"])
gaps = []
for u, l in st.items():
    l.sort(); gaps += [(b - a).total_seconds() / 86400 for a, b in zip(l, l[1:])]
gaps.sort()
bk = Counter("<1h" if g < 1/24 else "1h-1d" if g < 1 else "1-3d" if g < 3 else "3-7d" if g < 7 else "7-14d" if g < 14 else ">14d" for g in gaps)
print(f"\n== Khoảng cách giữa 2 session_started liên tiếp (n={len(gaps)}): trung vị {statistics.median(gaps):.2f} ngày")
print("  ", {k: bk[k] for k in ["<1h", "1h-1d", "1-3d", "3-7d", "7-14d", ">14d"]})
print("   session_started/người: trung vị", statistics.median(len(l) for l in st.values()), "| max", max(len(l) for l in st.values()))
