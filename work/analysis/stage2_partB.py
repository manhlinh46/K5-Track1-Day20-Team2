"""Chặng 2 · Số cho phần B dashboard + kiểm 3 giả thuyết. Ghi out/partB.json (chỉ số tổng hợp)."""
import json, os
from collections import Counter, defaultdict
from datetime import timedelta, date
from common import *

data = load()
L, S, VID, V, C, NE, NV = (data[k] for k in ("L", "S", "VID", "V", "C", "NE", "NV"))
U = real_users(L)
def wk(d): return d - timedelta(days=d.weekday())
act = {u for u, _, _ in traces(data, U, WIN_START, WIN_END)}
pc = {k: p for k, p in pair_coverage([r for r in V if r["t"].date() >= WIN_START], VID, act).items() if p["dur"]}
comp = lambda p: p["uniq"] / p["dur"] >= COMPLETE_THRESHOLD
B = {}

# ---- Video: mốc xa nhất đã phát trong video -------------------------------
pts = list(range(0, 101, 5))
started = [p for p in pc.values() if p["uniq"] > 0]
furthest = [
    max(min(end, p["dur"]) for start, end in p["segs"] if min(end, p["dur"]) > max(start, 0)) / p["dur"]
    for p in started
]
curve = [sum(position >= min(x, 99.5) / 100 for position in furthest) for x in pts]
B["dropoff"] = dict(x=pts, n=curve, base=len(pc))
B["no_play_pairs"] = len(pc) - len(started)
print("dropoff (% cặp đã phát tới mốc):", [f"{x}:{n/len(pc):.0%}" for x, n in zip(pts, curve)])
print(f"cặp mở mà không phát giây nào: {len(pc)-len(started)}/{len(pc)}")
# Theo độ dài video (H2)
bk = lambda d: "<3 phút" if d < 180 else "3–5 phút" if d < 300 else "5–7 phút" if d < 420 else "≥7 phút"
byl = defaultdict(lambda: [0, 0])
for p in pc.values():
    byl[bk(p["dur"])][0] += comp(p); byl[bk(p["dur"])][1] += 1
B["by_length"] = {k: byl[k] for k in ["<3 phút", "3–5 phút", "5–7 phút", "≥7 phút"]}
print("xem hết theo độ dài:", {k: f"{a}/{b}={a/b:.0%}" for k, (a, b) in B["by_length"].items()})
# chỉ tính cặp đã phát ≥1 giây
byl2 = defaultdict(lambda: [0, 0])
for p in started:
    byl2[bk(p["dur"])][0] += comp(p); byl2[bk(p["dur"])][1] += 1
B["by_length_started"] = {k: byl2[k] for k in ["<3 phút", "3–5 phút", "5–7 phút", "≥7 phút"]}
print("  (chỉ cặp đã phát):", {k: f"{a}/{b}={a/b:.0%}" for k, (a, b) in B["by_length_started"].items()})
# theo ngày học
byd = defaultdict(lambda: [0, 0, set()])
for (u, v), p in pc.items():
    byd[p["ngay_hoc"]][0] += comp(p); byd[p["ngay_hoc"]][1] += 1; byd[p["ngay_hoc"]][2].add(u)
B["by_day"] = {n: [a, b, len(s)] for n, (a, b, s) in sorted(byd.items())}

# ---- Trợ giảng AI: dùng ở đâu, lúc nào -------------------------------------
msgs = [r for r in C if r["ma_hv"] in act and WIN_START <= r["t"].date() <= WIN_END]
sc = [dict(x=float(r["vi_tri_trong_video_giay"]), y=int(r["ngay_hoc"]), btn=r["btn"]) for r in msgs if r["vi_tri_trong_video_giay"] and r["ngay_hoc"]]
B["ai_position_bins"] = [
    {"day": day, "second": second, "button": button, "count": count}
    for (day, second, button), count in sorted(Counter(
        (r["y"], max(0, min(600, int(r["x"] // 30) * 30)), r["btn"]) for r in sc
    ).items())
]
B["ai_scatter_missing"] = len(msgs) - len(sc)
B["ai_msgs"] = dict(total=len(msgs), btn=sum(r["btn"] for r in msgs))
hrs = [[0, 0] for _ in range(24)]
for r in msgs: hrs[r["t"].hour][1 if r["btn"] else 0] += 1
B["ai_hours"] = hrs
# % vị trí trong video (nối theo ngay_hoc không nối được video cụ thể → dùng giây)
xs = sorted(d["x"] for d in sc if not d["btn"])
B["ai_pos_self_quartiles"] = [xs[int(len(xs) * q)] for q in (.25, .5, .75)]
print(f"tin AI trong cửa sổ: {len(msgs)}, bấm nút {B['ai_msgs']['btn']}, thiếu vị trí {B['ai_scatter_missing']}; tứ phân vị giây (tự viết): {B['ai_pos_self_quartiles']}")
ai_day = Counter(int(r["ngay_hoc"]) for r in msgs if not r["btn"] and r["ngay_hoc"])
B["ai_by_day"] = dict(sorted(ai_day.items()))
print("tin tự viết theo ngày học:", B["ai_by_day"])

# ---- Sổ hiểu bài theo ngày từ 17/11 -----------------------------------------
days = [NOTEBOOK_LAUNCH + timedelta(days=i) for i in range((WIN_END - NOTEBOOK_LAUNCH).days + 1)]
op = defaultdict(set); wr = defaultdict(set); rw = defaultdict(set)
for r in NV:
    if r["ma_hv"] not in U: continue
    if r["su_kien"] == "so_hieu_bai_opened": op[r["t"].date()].add(r["ma_hv"])
    if r["su_kien"] == "so_hieu_bai_reviewed":
        wr[r["t"].date()].add(r["ma_hv"])
        if r["lan_nho_nhan_xet"] and int(r["lan_nho_nhan_xet"]) >= 2: rw[r["t"].date()].add(r["ma_hv"])
B["notebook_daily"] = dict(days=[str(d) for d in days], opened=[len(op[d]) for d in days],
                           wrote=[len(wr[d]) for d in days], rewrote=[len(rw[d]) for d in days])
openers = set().union(*op.values()); writers = {r["ma_hv"] for r in NE if r["ma_hv"] in U}
rewriters = {r["ma_hv"] for r in NE if r["ma_hv"] in U and r["so_lan_nho_nhan_xet"] and int(r["so_lan_nho_nhan_xet"]) >= 2}
B["notebook_funnel"] = dict(active_post=len({u for u, _, _ in traces(data, U, NOTEBOOK_LAUNCH, WIN_END)}),
                            opened=len(openers), wrote=len(writers), rewrote=len(rewriters),
                            entries=len([r for r in NE if r["ma_hv"] in U]),
                            groups=dict(Counter(L[u]["nhom_lop"] for u in writers)))
print("sổ:", B["notebook_funnel"])
print("  theo ngày opened:", B["notebook_daily"]["opened"]); print("  wrote:", B["notebook_daily"]["wrote"])

# ---- Giả thuyết ---------------------------------------------------------------
ldays = defaultdict(set)
for u, t, k in traces(data, act, WIN_START, WIN_END, ("V", "C", "NE", "NV")): ldays[u].add(t.date())
ai_self = {r["ma_hv"] for r in msgs if not r["btn"]}
viewers = {k[0] for k in pc}
def avg_comp(us):
    us = [u for u in us if u in viewers]
    c = [sum(comp(p) for k, p in pc.items() if k[0] == u) for u in us]
    return len(us), sum(c) / len(us) if us else 0, sum(1 for x in c if x > 0) / len(us) if us else 0
def ret1(us):
    last = wk(date(2026, 11, 23)); base = [u for u in us if ldays[u] and wk(min(ldays[u])) + timedelta(weeks=1) <= last]
    a = sum(1 for u in base if any(wk(d) == wk(min(ldays[u])) + timedelta(weeks=1) for d in ldays[u])); return a, len(base)
h1 = {}
for name, us in [("tự viết AI", ai_self & viewers), ("không tự viết AI", viewers - ai_self)]:
    n, m, share = avg_comp(us); r = ret1(us)
    h1[name] = dict(n=n, avg_completed=m, share_any=share, ret1=r)
    print(f"H1 {name}: n={n}, TB video xem hết {m:.2f}, % có ≥1 xem hết {share:.0%}, retention tuần 1 {r[0]}/{r[1]}={pct(*r)}")
# kiểm soát: chỉ người đã có ≥1 video xem hết TRƯỚC tin AI đầu tiên? → đơn giản hoá: so trong nhóm có ≥3 ngày học
for name, us in [("tự viết AI, ≥3 ngày học", {u for u in ai_self & viewers if len(ldays[u]) >= 3}),
                 ("không tự viết AI, ≥3 ngày học", {u for u in viewers - ai_self if len(ldays[u]) >= 3})]:
    n, m, share = avg_comp(us); h1[name] = dict(n=n, avg_completed=m, share_any=share)
    print(f"H1 {name}: n={n}, TB video xem hết {m:.2f}, % có ≥1 xem hết {share:.0%}")
B["H1"] = h1
B["H2"] = B["by_length_started"]
post = {u for u, _, _ in traces(data, U, NOTEBOOK_LAUNCH, WIN_END)}
# H3: người viết sổ vs người chỉ mở sổ vs không mở: số ngày học sau lần đầu dùng sổ / sau 17/11
def days_after(us, start):
    return [len([d for d in ldays[u] if d > start.get(u, NOTEBOOK_LAUNCH)]) for u in us]
first_nb = {}
for r in NV:
    if r["ma_hv"] in U: first_nb[r["ma_hv"]] = min(first_nb.get(r["ma_hv"], r["t"].date()), r["t"].date())
h3 = {}
for name, us in [("viết ≥1 ý", writers & post), ("chỉ mở sổ", (openers - writers) & post)]:
    da = days_after(us, first_nb)
    h3[name] = dict(n=len(us), returned=sum(1 for x in da if x > 0), avg_days=sum(da) / len(da))
    print(f"H3 {name}: n={len(us)}, có học lại vào ngày sau lần đầu dùng sổ: {h3[name]['returned']}/{len(us)} = {pct(h3[name]['returned'], len(us))}, TB {h3[name]['avg_days']:.1f} ngày")
B["H3"] = h3

# ---- "Học trước": lần mở đầu tiên bài N so với ngày đỉnh của bài N trong cùng nhóm lớp
first = {}
for r in V:
    if r["ma_hv"] in act and r["su_kien"] == "video_opened":
        k = (r["ma_hv"], int(r["ngay_hoc"])); first[k] = min(first.get(k, r["t"]), r["t"])
peak_cnt = defaultdict(lambda: defaultdict(set))
for (u, n), t in first.items(): peak_cnt[(L[u]["nhom_lop"], n)][t.date()].add(u)
peak = {g: max(d, key=lambda x: len(d[x])) for g, d in peak_cnt.items() if sum(len(s) for s in d.values()) >= 10}
rel = Counter()
for (u, n), t in first.items():
    g = (L[u]["nhom_lop"], n)
    if g in peak:
        k = (t.date() - peak[g]).days; rel["truoc" if k < 0 else "dung" if k == 0 else "sau"] += 1
B["pre_class"] = dict(rel)
tot = sum(rel.values())
print("học trước (người×bài, bài có ≥10 người trong nhóm):", {k: f"{v} ({v/tot:.0%})" for k, v in rel.items()})

os.makedirs("out", exist_ok=True)
json.dump(B, open("out/partB.json", "w", encoding="utf-8"), ensure_ascii=False, default=str)
