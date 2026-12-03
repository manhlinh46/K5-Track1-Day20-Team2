"""Chặng 2 · Bước 2 / N1: soi nhóm tài khoản và hành vi bất thường. Chạy: python stage2_accounts.py ../../data"""
import csv, sys, re
from collections import Counter, defaultdict
D = sys.argv[1] if len(sys.argv) > 1 else "../../data"
def rows(f):
    with open(f"{D}/{f}", encoding="utf-8-sig", newline="") as fh: yield from csv.DictReader(fh)
lr = {r["ma_hv"]: r for r in rows("01_learners.csv")}
files = {"02": "02_app_sessions.csv", "04": "04_video_events.csv", "05": "05_tutor_chat.csv",
         "06": "06_ai_classmate_messages.csv", "07": "07_notebook_entries.csv", "08": "08_notebook_events.csv"}
cnt = {k: Counter(r["ma_hv"] for r in rows(f)) for k, f in files.items()}
chat = list(rows("05_tutor_chat.csv"))
days = defaultdict(set)
for k, f in files.items():
    col = "tao_luc_vn" if k == "07" else "thoi_diem_vn"
    for r in rows(f): days[r["ma_hv"]].add(r[col][:10])

grp = defaultdict(list)
for u, r in lr.items(): grp[r["nhom_lop"]].append(u)
print("== Theo nhom_lop: tài khoản | có dấu vết bất kỳ | % | khoa | ngày tạo | dòng/người hoạt động (02,04,05)")
for g, us in sorted(grp.items(), key=lambda x: -len(x[1])):
    act = [u for u in us if any(cnt[k][u] for k in cnt)]
    kh = Counter(lr[u]["khoa"] or "-" for u in us); nt = Counter(lr[u]["ngay_tao_tai_khoan"] for u in us)
    per = [round(sum(cnt[k][u] for u in act) / max(len(act), 1), 1) for k in ("02", "04", "05")]
    print(f"  {g!r:20} {len(us):>4} | {len(act):>4} | {len(act)/len(us):>4.0%} | {dict(kh)} | {dict(nt.most_common(3))} | {per}")

orphan = set().union(*[set(c) for c in cnt.values()]) - set(lr)
print(f"\n== ma_hv có dấu vết nhưng không có trong 01: {len(orphan)}")
tot_act = sum(1 for u in lr if any(cnt[k][u] for k in cnt))
print(f"== Tổng: {len(lr)} tài khoản, {tot_act} có dấu vết ({tot_act/len(lr):.1%}), {len(lr)-tot_act} chưa từng có dấu vết")

print("\n== Top 15 người nhắn nhiều nhất (05): ma_hv | nhóm | số tin | số ngày hoạt động | % tin bấm nút | mẫu tin dò hệ thống")
probe = re.compile(r"(prompt|system|bỏ qua|ignore|hướng dẫn hệ thống|lời dặn|model gì|bạn là ai|test|thử|jailbreak)", re.I)
byu = defaultdict(list)
for r in chat: byu[r["ma_hv"]].append(r)
for u, ms in sorted(byu.items(), key=lambda x: -len(x[1]))[:15]:
    bt = sum(m["cau_hoc_vien_viet"].lower().startswith("giải thích giúp mình đoạn này") or "vì sao mình chọn sai câu này" in m["cau_hoc_vien_viet"].lower() for m in ms)
    pr = sum(bool(probe.search(m["cau_hoc_vien_viet"])) for m in ms)
    print(f"  {u} | {lr.get(u,{}).get('nhom_lop','?'):16} | {len(ms):>3} | {len(days[u]):>2} | {bt/len(ms):.0%} | {pr}")

print("\n== Top 10 nhiều dòng 04 nhất: ma_hv | nhóm | dòng 04 | số video khác nhau | số ngay_hoc khác nhau | số ngày")
v = defaultdict(set); nh = defaultdict(set)
for r in rows("04_video_events.csv"): v[r["ma_hv"]].add(r["video"]); nh[r["ma_hv"]].add(r["ngay_hoc"])
for u, c in cnt["04"].most_common(10):
    print(f"  {u} | {lr[u]['nhom_lop']:16} | {c:>5} | {len(v[u]):>3} | {len(nh[u]):>2} | {len(days[u])}")

for g in ["dev", "labcoach-k3", "(không ghi)"]:
    us = [u for u in grp[g] if any(cnt[k][u] for k in cnt)]
    print(f"\n== {g}: {len(us)} người có dấu vết")
    for u in sorted(us, key=lambda u: -sum(cnt[k][u] for k in cnt))[:12]:
        print(f"  {u} | khoa={lr[u]['khoa'] or '-'} tạo={lr[u]['ngay_tao_tai_khoan']} | " + " ".join(f"{k}:{cnt[k][u]}" for k in cnt if cnt[k][u]) + f" | ngày={len(days[u])} | ngay_hoc={len(nh[u])}")
