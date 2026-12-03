"""Chặng 1 · Kiểm những chỗ dấu vết có thể nói sai. Chạy: python stage1_traces.py ../../data"""
import csv, sys
from collections import Counter, defaultdict
D = sys.argv[1] if len(sys.argv) > 1 else "../../data"
def rows(f):
    with open(f"{D}/{f}", encoding="utf-8-sig", newline="") as fh: yield from csv.DictReader(fh)
dur = {r["video"]: float(r["do_dai_giay"]) for r in rows("03_videos.csv") if r["do_dai_giay"]}
ve = list(rows("04_video_events.csv"))

# 1) video_ended: người×video có video_ended nhưng phần thực phát (gộp đoạn trùng) < 50% / 90%
segs = defaultdict(list); ended = set(); seek_end = set()
for r in ve:
    k = (r["ma_hv"], r["video"])
    if r["su_kien"] == "video_ended": ended.add(k)
    if r["su_kien"] == "video_seeked" and r["video"] in dur and r["tua_den_giay"]:
        if float(r["tua_den_giay"]) >= dur[r["video"]] * 0.95: seek_end.add(k)
    if r["su_kien"] == "video_segments_flushed" and r["cac_doan_da_xem"]:
        for p in r["cac_doan_da_xem"].split(";"):
            a, b = p.split("-"); segs[k].append((float(a), float(b)))
def cover(iv):
    iv = sorted(iv); tot = 0; cs = ce = None
    for a, b in iv:
        if cs is None or a > ce:
            if cs is not None: tot += ce - cs
            cs, ce = a, b
        else: ce = max(ce, b)
    return tot + (ce - cs if cs is not None else 0)
def raw(iv): return sum(b - a for a, b in iv)
e = [k for k in ended if k[1] in dur]
cov = {k: cover(segs[k]) / dur[k[1]] for k in e}
print(f"== người×video có video_ended (có độ dài): {len(e)}")
print(f"   trong đó phần thật phát (gộp trùng) <50%: {sum(v<.5 for v in cov.values())} | <90%: {sum(v<.9 for v in cov.values())}")
print(f"   có tua tới ≥95% độ dài: {sum(k in seek_end for k in e)}")
over = [k for k in segs if k[1] in dur and raw(segs[k]) / dur[k[1]] > 1.0]
print(f"== người×video cộng thẳng đoạn > 100% độ dài: {len(over)} / {sum(1 for k in segs if k[1] in dur)}")
print("== ly_do_ghi:", dict(Counter(r["ly_do_ghi"] for r in ve if r["su_kien"] == "video_segments_flushed")))
print("== tua_qua_cau_hoi=1:", sum(r["tua_qua_cau_hoi"] == "1" for r in ve))

# 2) chat
ch = list(rows("05_tutor_chat.csv"))
bt = sum(r["cau_hoc_vien_viet"].strip().lower().startswith("giải thích giúp mình đoạn này") for r in ch)
ws = sum("vì sao mình chọn sai câu này" in r["cau_hoc_vien_viet"].lower() for r in ch)
print(f"\n== 05: {len(ch)} tin | câu bôi đen slide: {bt} | nút chọn sai: {ws}")
print("   kenh:", dict(Counter(r["kenh"] for r in ch)), "| kieu:", dict(Counter(r["kieu"] for r in ch)))
print("   dang_lam_bai:", dict(Counter(r["dang_lam_bai"] for r in ch if r["dang_lam_bai"])))
print("   agent_tra_loi:", dict(Counter(r["agent_tra_loi"] for r in ch).most_common(6)))
ss_users = set(r["ma_hv"] for r in rows("02_app_sessions.csv"))
cu = set(r["ma_hv"] for r in ch)
print(f"   người có chat: {len(cu)}, trong đó không có dòng nào ở 02: {len(cu - ss_users)}")
vu = set(r["ma_hv"] for r in ve)
print(f"   người có video events: {len(vu)}, không có dòng nào ở 02: {len(vu - ss_users)}")

# 3) 06: lời bạn học AI hiện ra vs được trả lời
c6 = list(rows("06_ai_classmate_messages.csv"))
rep = sum(r["kieu"] == "reply" for r in ch)
print(f"\n== 06: {len(c6)} lời hiện ra | agent: {dict(Counter(r['agent'] for r in c6))}")
print(f"   tin reply ở 05: {rep} (~{rep/len(c6):.1%} số lời hiện ra)")

# 4) notebook
ne = list(rows("08_notebook_events.csv"))
print("\n== 08 su_kien:", dict(Counter(r["su_kien"] for r in ne)))
op = set(r["ma_hv"] for r in ne if r["su_kien"] == "so_hieu_bai_opened")
wr = set(r["ma_hv"] for r in rows("07_notebook_entries.csv"))
rv = set(r["ma_hv"] for r in ne if r["su_kien"] == "so_hieu_bai_reviewed")
print(f"   người mở sổ: {len(op)} | người có ý đã viết (07): {len(wr)} | người được nhận xét (08 reviewed): {len(rv)}")
