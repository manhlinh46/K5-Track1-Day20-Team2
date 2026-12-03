"""Chặng 1 · Mỗi nhóm lớp xem nội dung ngày N vào ngày nào, giờ nào. Chạy: python stage1_cohorts.py ../../data"""
import csv, sys
from collections import Counter, defaultdict
from datetime import datetime
D = sys.argv[1] if len(sys.argv) > 1 else "../../data"
WD = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
def rows(f):
    with open(f"{D}/{f}", encoding="utf-8-sig", newline="") as fh: yield from csv.DictReader(fh)
grp = {r["ma_hv"]: r["nhom_lop"] for r in rows("01_learners.csv")}
vo = [r for r in rows("04_video_events.csv") if r["su_kien"] == "video_opened"]
for r in vo: r["t"] = datetime.strptime(r["thoi_diem_vn"], "%Y-%m-%d %H:%M:%S")

print("== Người mở video theo nhóm lớp:", dict(Counter(grp.get(u, "?") for u in set(r["ma_hv"] for r in vo))))
for g in ["AI20K Level 3-4", "AI20K Level 2", "3A", "3B", "2A", "2B", "(không ghi)", "labcoach-k3", "dev"]:
    rs = [r for r in vo if grp.get(r["ma_hv"]) == g]
    if not rs: continue
    print(f"\n## {g}: {len(set(r['ma_hv'] for r in rs))} người, {min(r['t'] for r in rs).date()} → {max(r['t'] for r in rs).date()}")
    by = defaultdict(lambda: defaultdict(set))
    for r in rs: by[int(r["ngay_hoc"])][r["t"].date()].add(r["ma_hv"])
    for n in sorted(by):
        pk = max(by[n], key=lambda d: len(by[n][d]))
        tot = len(set().union(*by[n].values()))
        print(f"   ngày học {n:>2}: {tot:>3} người, đỉnh {pk} {WD[pk.weekday()]} ({len(by[n][pk])})")

# Giờ mở video trong giai đoạn cao điểm 09/11–28/11, tách T2–T6 / T7–CN
win = [r for r in vo if datetime(2026, 11, 9) <= r["t"] < datetime(2026, 11, 29)]
wk = Counter(r["t"].hour for r in win if r["t"].weekday() < 5)
we = Counter(r["t"].hour for r in win if r["t"].weekday() >= 5)
print("\n== video_opened theo giờ, 09–28/11, T2–T6:", [wk[h] for h in range(24)])
print("== video_opened theo giờ, 09–28/11, T7–CN:", [we[h] for h in range(24)])

# Với AI20K (đợt tháng 11): một người xem bài N vào ngày đỉnh của bài N, ngày trước, hay ngày sau?
g = {"AI20K Level 3-4", "AI20K Level 2"}
rs = [r for r in vo if grp.get(r["ma_hv"]) in g]
by = defaultdict(lambda: defaultdict(set))
for r in rs: by[int(r["ngay_hoc"])][r["t"].date()].add(r["ma_hv"])
rel = Counter()
for n in by:
    pk = max(by[n], key=lambda d: len(by[n][d]))
    first = {}
    for r in rs:
        if int(r["ngay_hoc"]) == n:
            u = r["ma_hv"]; first[u] = min(first.get(u, r["t"]), r["t"])
    for u, t in first.items():
        k = (t.date() - pk).days
        rel["<-1" if k < -1 else ">+2" if k > 2 else f"{k:+d}"] += 1
tot = sum(rel.values())
print("\n== AI20K: lần mở ĐẦU TIÊN bài N so với ngày đỉnh của bài N (người×bài):",
      {k: f"{rel[k]} ({rel[k]/tot:.0%})" for k in ["<-1", "-1", "+0", "+1", "+2", ">+2"]})
