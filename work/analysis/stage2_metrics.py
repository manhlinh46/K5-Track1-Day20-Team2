"""Chặng 2 · Năm ngã rẽ + bộ metric. Mỗi ngã rẽ tính theo hai (hoặc ba) phương án.
Chạy: python stage2_metrics.py   → in bảng và ghi out/stage2.json (chỉ số tổng hợp, không có chữ người học)."""
import json, os, statistics
from collections import Counter, defaultdict
from datetime import timedelta, date, datetime
from common import *

data = load()
L, S, VID, V, C, A, NE, NV = (data[k] for k in ("L", "S", "VID", "V", "C", "A", "NE", "NV"))
R = {}
def wk(d): return d - timedelta(days=d.weekday())
LEARN = ("V", "C", "NE", "NV")  # hành vi "học" (bỏ 02 = chỉ mở app, bỏ 06 = AI tự nói)


def video_completion_times(video, pairs):
    """Thời điểm flush đầu tiên mà phần đã phát đạt ngưỡng N3."""
    segments = defaultdict(list)
    completed = {}
    for row in sorted(video, key=lambda row: row["t"]):
        key = row["ma_hv"], row["video"]
        if (key not in pairs or key in completed or row["su_kien"] != "video_segments_flushed"
                or not row["cac_doan_da_xem"]):
            continue
        duration = pairs[key]["dur"]
        segments[key].extend(parse_segments(row["cac_doan_da_xem"]))
        if covered(segments[key], duration) >= COMPLETE_THRESHOLD * duration:
            completed[key] = row["t"]
    return completed


# ============ N1 · Lọc tài khoản ==========================================
def active_set(users, start=WIN_START, end=WIN_END, files=("S", "V", "C", "A", "NE", "NV")):
    return {u for u, _, _ in traces(data, users, start, end, files)}

def headline(users, label):
    act = active_set(users)
    pc = {k: p for k, p in pair_coverage(V, VID, act).items() if p["dur"]}
    comp = sum(p["uniq"] / p["dur"] >= COMPLETE_THRESHOLD for p in pc.values())
    ai = {r["ma_hv"] for r in C if r["ma_hv"] in act and WIN_START <= r["t"].date() <= WIN_END and not r["btn"]}
    msgs = Counter(r["ma_hv"] for r in C if r["ma_hv"] in act)
    top = msgs.most_common(1)[0]
    vrows = Counter(r["ma_hv"] for r in V if r["ma_hv"] in act)
    out = dict(accounts=len(users), active=len(act), pairs=len(pc), completed=comp,
               completion=comp / len(pc), ai_users=len(ai), ai_rate=len(ai) / len(act),
               top_msg_user=top[0], top_msg_group=L[top[0]]["nhom_lop"], top_msg=top[1],
               top_video_group=L[vrows.most_common(1)[0][0]]["nhom_lop"])
    print(f"  {label:38} tài khoản {out['accounts']:>4} | hoạt động {out['active']:>3} | xem hết {comp}/{len(pc)} = {out['completion']:.1%}"
          f" | dùng AI (tự viết) {len(ai)}/{len(act)} = {out['ai_rate']:.1%} | nhắn nhiều nhất: {top[1]} tin ({out['top_msg_group']})")
    return out

print("== N1 · Lọc tài khoản (khoảng 07/10–30/11, xem hết = ≥90% phát thật)")
U_ALL = set(L)
U = real_users(L)                       # chọn: bỏ dev + labcoach-k3
U_ALT = real_users(L, EXCLUDE_GROUPS_ALT)  # bỏ thêm (không ghi)
R["N1"] = dict(none=headline(U_ALL, "Không lọc"),
               chosen=headline(U, "Bỏ dev + labcoach-k3 (CHỌN)"),
               alt=headline(U_ALT, "Bỏ thêm (không ghi)"))

# ============ N2 · Ai là người hoạt động ===================================
print("\n== N2 · Người hoạt động")
actA = active_set(U)                                            # chọn
actB = active_set(U, start=None, end=None)                      # toàn bộ 10/09–30/11
actC = {r["ma_hv"] for r in S if r["ma_hv"] in U and r["su_kien"] == "session_started" and WIN_START <= r["t"].date() <= WIN_END}
chat_only = {r["ma_hv"] for r in C if r["ma_hv"] in U} - {r["ma_hv"] for r in S}
early_only = actB - actA
R["N2"] = dict(A=len(actA), B=len(actB), C=len(actC), chat_no_session=len(chat_only), before_window_only=len(early_only),
               A_share=len(actA) / len(U), B_share=len(actB) / len(U))
print(f"  A (CHỌN) có dấu vết ở bất kỳ file nào, 07/10–30/11: {len(actA)} ({len(actA)/len(U):.1%} của {len(U)} tài khoản)")
print(f"  B có dấu vết bất kỳ, toàn bộ 10/09–30/11:          {len(actB)} ({len(actB)/len(U):.1%})  | chỉ hoạt động trước 07/10: {len(early_only)}")
print(f"  C chỉ tính người có session_started (02), 07/10–30/11: {len(actC)}")
print(f"  Người có chat nhưng không có dòng nào ở 02: {len(chat_only)}")
ai_A = {r["ma_hv"] for r in C if r["ma_hv"] in actA and WIN_START <= r["t"].date() and not r["btn"]}
ai_B = {r["ma_hv"] for r in C if r["ma_hv"] in actB and not r["btn"]}
ai_B_btn = {r["ma_hv"] for r in C if r["ma_hv"] in actB}
ai_A_btn = {r["ma_hv"] for r in C if r["ma_hv"] in actA and WIN_START <= r["t"].date()}
R["N2"]["ai"] = dict(A_self=len(ai_A), A_any=len(ai_A_btn), B_self=len(ai_B), B_any=len(ai_B_btn))
print(f"  → % dùng trợ giảng AI: A tự viết {pct(len(ai_A), len(actA))} | A kể cả bấm nút {pct(len(ai_A_btn), len(actA))}"
      f" | B tự viết {pct(len(ai_B), len(actB))} | B kể cả bấm nút {pct(len(ai_B_btn), len(actB))}"
      f" | chia cho tổng tài khoản (tự viết, A) {pct(len(ai_A), len(U))}")

# ============ N3 · Xem hết =================================================
print("\n== N3 · Xem hết")
video_window = [r for r in V if WIN_START <= r["t"].date() <= WIN_END]
pcall = pair_coverage(video_window, VID, actA)
pc = {k: p for k, p in pcall.items() if p["dur"]}
nodur = len(pcall) - len(pc)
def rate(f): n = sum(1 for p in pc.values() if f(p)); return n, n / len(pc)
ch = rate(lambda p: p["uniq"] / p["dur"] >= .9)
end = rate(lambda p: p["ended"])
raw = rate(lambda p: p["raw"] / p["dur"] >= .9)
t80 = rate(lambda p: p["uniq"] / p["dur"] >= .8)
t95 = rate(lambda p: p["uniq"] / p["dur"] >= .95)
end_not = sum(1 for p in pc.values() if p["ended"] and p["uniq"] / p["dur"] < .9)
cov_not_end = sum(1 for p in pc.values() if not p["ended"] and p["uniq"] / p["dur"] >= .9)
raw_over = sum(1 for p in pc.values() if p["raw"] / p["dur"] > 1)
# đơn vị = mỗi lượt mở: gán mỗi lần flush cho lần mở gần nhất trước đó của cùng cặp
opens = defaultdict(list)
for r in V:
    if r["ma_hv"] in actA and r["su_kien"] == "video_opened" and r["video"] in VID and VID[r["video"]]["do_dai_giay"] and r["t"].date() >= WIN_START:
        opens[(r["ma_hv"], r["video"])].append(r["t"])
lseg = defaultdict(list)
for r in V:
    k = (r["ma_hv"], r["video"])
    if r["su_kien"] == "video_segments_flushed" and k in opens:
        prev = [t for t in opens[k] if t <= r["t"]]
        if prev: lseg[(k, max(prev))] += parse_segments(r["cac_doan_da_xem"])
nl = sum(len(v) for v in opens.values())
lc = sum(1 for k, ts_ in opens.items() for t in ts_ if covered(lseg[(k, t)], float(VID[k[1]]["do_dai_giay"])) / float(VID[k[1]]["do_dai_giay"]) >= .9)
viewers = {k[0] for k in pc}
lr_comp = {k[0] for k, p in pc.items() if p["uniq"] / p["dur"] >= .9}
lr_end = {k[0] for k, p in pc.items() if p["ended"]}
R["N3"] = dict(pairs=len(pc), nodur_pairs=nodur, chosen=ch, ended=end, raw=raw, t80=t80, t95=t95,
               ended_but_lt90=end_not, cov90_no_ended=cov_not_end, raw_over_100=raw_over,
               per_open=(lc, nl, lc / nl), viewers=len(viewers), learners_any_complete=len(lr_comp),
               learners_any_ended=len(lr_end))
print(f"  Cặp người×video có độ dài: {len(pc)} (bỏ {nodur} cặp thuộc 6 video không có độ dài)")
print(f"  CHỌN  phát thật (gộp trùng) ≥90%: {ch[0]} = {ch[1]:.1%}  | ngưỡng 80%: {t80[1]:.1%} | 95%: {t95[1]:.1%}")
print(f"  BỎ    có sự kiện video_ended:      {end[0]} = {end[1]:.1%}  | có ended mà phát <90%: {end_not} | phát ≥90% mà không có ended: {cov_not_end}")
print(f"  BỎ    cộng thẳng (tính trùng) ≥90%: {raw[0]} = {raw[1]:.1%}  | cộng thẳng >100%: {raw_over} cặp")
print(f"  BỎ    đơn vị = mỗi lượt mở: {lc}/{nl} = {lc/nl:.1%}")
print(f"  Theo người: {len(lr_comp)}/{len(viewers)} = {len(lr_comp)/len(viewers):.1%} người mở video có ≥1 video xem hết (luật ended: {len(lr_end)/len(viewers):.1%})")

# ============ N4 · Người dùng Sổ hiểu bài =================================
print("\n== N4 · Sổ hiểu bài")
openers = {r["ma_hv"] for r in NV if r["ma_hv"] in U and r["su_kien"] == "so_hieu_bai_opened"}
writers = {r["ma_hv"] for r in NE if r["ma_hv"] in U}
reviewed = {r["ma_hv"] for r in NV if r["ma_hv"] in U and r["su_kien"] == "so_hieu_bai_reviewed"}
rewrite = {r["ma_hv"] for r in NE if r["ma_hv"] in U and r["so_lan_nho_nhan_xet"] and int(r["so_lan_nho_nhan_xet"]) >= 2}
act_post = active_set(U, start=NOTEBOOK_LAUNCH)
dens = dict(accounts=len(U), active=len(actA), active_post=len(act_post))
R["N4"] = dict(openers=len(openers), writers=len(writers), reviewed=len(reviewed), rewrite=len(rewrite),
               writers_not_open=len(writers - openers), **dens)
for name, num in [("mở sổ", openers), ("viết ≥1 ý (CHỌN)", writers), ("viết lại sau nhận xét (nhờ ≥2 lần)", rewrite)]:
    print(f"  {name:36} {len(num):>3} | /tài khoản {pct(len(num), len(U))} | /hoạt động 07/10–30/11 {pct(len(num), len(actA))} | /hoạt động từ 17/11 (CHỌN) {pct(len(num), len(act_post))}")
print(f"  mẫu số: tài khoản {len(U)}, hoạt động {len(actA)}, hoạt động từ 17/11 {len(act_post)}; người viết mà không có dòng mở sổ: {len(writers-openers)}")

# ============ N5 · Quay lại ===============================================
print("\n== N5 · Quay lại")
sess = Counter(r["ma_hv"] for r in S if r["ma_hv"] in actA and r["su_kien"] == "session_started" and r["t"].date() >= WIN_START)
ldays = defaultdict(set)
for u, t, k in traces(data, actA, WIN_START, WIN_END, LEARN): ldays[u].add(t.date())
ret_sess = sum(1 for u in actA if sess[u] >= 2)
ret_days = sum(1 for u in actA if len(ldays[u]) >= 2)
fewer = sum(1 for u in actA if len(ldays[u]) > sess[u])
zero_sess = sum(1 for u in actA if sess[u] == 0 and ldays[u])
same_day = sum(1 for u in actA if sess[u] >= 2 and len(ldays[u]) <= 1)
R["N5"] = dict(ret_sessions=ret_sess, ret_days=ret_days, base=len(actA), more_days_than_sessions=fewer,
               zero_sessions_but_learning=zero_sess, multi_session_one_day=same_day)
print(f"  CHỌN 'quay lại' = ≥2 ngày khác nhau có hành vi học: {ret_days}/{len(actA)} = {ret_days/len(actA):.1%}")
print(f"  BỎ   'quay lại' = ≥2 session_started:               {ret_sess}/{len(actA)} = {ret_sess/len(actA):.1%}")
print(f"  người có số ngày học > số phiên (phiên kéo dài nhiều ngày / không ghi phiên): {fewer} | 0 phiên mà vẫn có học: {zero_sess} | ≥2 phiên nhưng chỉ 1 ngày học: {same_day}")

# Retention theo tuần (6 thành phần)
last_full_week = wk(date(2026, 11, 23))
first_w = {u: wk(min(ldays[u])) for u in actA if ldays[u]}
lweeks = defaultdict(set)
for u, ds in ldays.items():
    for d in ds: lweeks[u].add(wk(d))
sweeks = defaultdict(set)
for r in S:
    if r["ma_hv"] in actA and r["su_kien"] == "session_started" and r["t"].date() >= WIN_START: sweeks[r["ma_hv"]].add(wk(r["t"].date()))
ret = {}
for k in (1, 2, 3):
    base = [u for u, w in first_w.items() if w + timedelta(weeks=k) <= last_full_week]
    a = sum(1 for u in base if first_w[u] + timedelta(weeks=k) in lweeks[u])
    b = sum(1 for u in base if first_w[u] + timedelta(weeks=k) in sweeks[u])
    ret[k] = dict(base=len(base), learn=a, sess=b)
    print(f"  Retention tuần {k}: học lại {a}/{len(base)} = {pct(a, len(base))} | có phiên (02) {b}/{len(base)} = {pct(b, len(base))}")
R["retention"] = ret
# Theo nhóm lớp chính, đợt tháng 11
ai20 = [u for u in first_w if L[u]["nhom_lop"] == "AI20K Level 3-4"]
for k in (1, 2):
    base = [u for u in ai20 if first_w[u] + timedelta(weeks=k) <= last_full_week]
    a = sum(1 for u in base if first_w[u] + timedelta(weeks=k) in lweeks[u])
    print(f"    chỉ AI20K Level 3-4, tuần {k}: {a}/{len(base)} = {pct(a, len(base))}")
    R["retention"][f"ai20_{k}"] = dict(base=len(base), learn=a)

# ============ Activation ==================================================
print("\n== Activation")
first_learn = {u: min(t for uu, t, k in traces(data, {u}, WIN_START, WIN_END, LEARN)) for u in first_w}
video_completed_at = video_completion_times(video_window, pc)
comp_times = defaultdict(list)
for (user, _), completed_at in video_completed_at.items():
    comp_times[user].append(completed_at)
def activated(u, start, days=7):
    return any(start <= t <= start + timedelta(days=days) for t in comp_times[u])
base_act = [u for u in first_learn if first_learn[u].date() + timedelta(days=7) <= WIN_END]
a1 = sum(activated(u, first_learn[u]) for u in base_act)
a2 = sum(activated(u, datetime.fromisoformat(L[u]["ngay_tao_tai_khoan"])) for u in base_act)
R["activation"] = dict(base=len(base_act), from_first=a1, from_created=a2)
print(f"  CHỌN mốc = lần học đầu tiên, xem hết ≥1 video trong 7 ngày: {a1}/{len(base_act)} = {pct(a1, len(base_act))}")
print(f"  BỎ   mốc = ngày tạo tài khoản, cùng luật:                    {a2}/{len(base_act)} = {pct(a2, len(base_act))}")

# ============ North Star: bài đạt ngưỡng video ============================
print("\n== North Star · bài đạt ngưỡng video (người × ngày học xem hết ≥50% video có độ dài)")
nvid = Counter(int(v["ngay_hoc"]) for v in VID.values() if v["do_dai_giay"])
done = defaultdict(list)
for (user, video), completed_at in video_completed_at.items():
    done[(user, pc[(user, video)]["ngay_hoc"])].append(completed_at)
lessons = {}
for (user, lesson), timestamps in done.items():
    required = (nvid[lesson] + 1) // 2
    if len(timestamps) >= required:
        lessons[(user, lesson)] = sorted(timestamps)[required - 1]
weekly = Counter(wk(t.date()) for t in lessons.values())
wact = defaultdict(set)
for u, ds in ldays.items():
    for d in ds: wact[wk(d)].add(u)
R["north_star"] = {str(w): dict(lessons=weekly[w], active=len(wact[w])) for w in sorted(wact)}
print(f"  tổng bài đạt ngưỡng: {len(lessons)} (người×ngày học có ≥1 video xem hết: {len(done)})")
for w in sorted(wact):
    print(f"   tuần {w}: {weekly[w]:>4} bài đạt ngưỡng | {len(wact[w]):>3} người học | {weekly[w]/len(wact[w]):.2f} bài/người")
# phương án bỏ: chỉ cần 1 video xem hết
R["north_star_alt_total"] = len(done)

# ============ Guardrail: bài xong có tự xử lý ý ==========================
self_days = defaultdict(set)  # (u, ngay_hoc) có tin tự viết hoặc viết sổ
for r in C:
    if r["ma_hv"] in actA and WIN_START <= r["t"].date() <= WIN_END and not r["btn"] and r["ngay_hoc"]:
        self_days[(r["ma_hv"], int(r["ngay_hoc"]))].add(1)
for r in NE:
    if r["ma_hv"] in actA and WIN_START <= r["t"].date() <= WIN_END and r["ngay_hoc"]:
        self_days[(r["ma_hv"], int(r["ngay_hoc"]))].add(2)
g = sum(1 for k in lessons if k in self_days)
R["guardrail"] = dict(lessons=len(lessons), with_self=g)
print(f"\n== Canh chừng · bài học xong có kèm tự xử lý ý (tin tự viết hoặc viết sổ cùng ngày học): {g}/{len(lessons)} = {pct(g, len(lessons))}")
lat = sorted(int(r["do_tre_ms"]) for r in C if r["do_tre_ms"] and r["ma_hv"] in actA)
R["latency"] = dict(p50=lat[len(lat)//2], p90=lat[int(.9*len(lat))], n=len(lat))
print(f"   độ trễ AI: p50 {lat[len(lat)//2]/1000:.1f}s, p90 {lat[int(.9*len(lat))]/1000:.1f}s (n={len(lat)})")

# ============ Engagement: độ rộng ========================================
feat = defaultdict(set)
for k, p in pc.items():
    if p["uniq"] / p["dur"] >= .9: feat[k[0]].add("video")
for u in ai_A: feat[u].add("ai")
for u in writers & actA: feat[u].add("so")
br = Counter(len(feat[u]) for u in actA)
R["breadth"] = {str(k): br[k] for k in range(4)}
print(f"\n== Engagement · độ rộng (số tính năng dùng có giá trị: xem hết / tự viết AI / viết sổ): {dict(sorted(br.items()))} trên {len(actA)} người")
dpw = Counter(len([d for d in ldays[u] if wk(d) == w]) for u in ldays for w in lweeks[u])
R["days_per_week"] = {str(k): v for k, v in sorted(dpw.items())}
print(f"   tần suất · số ngày học trong một tuần có học: {dict(sorted(dpw.items()))}")

os.makedirs("out", exist_ok=True)
json.dump(R, open("out/stage2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("\n→ out/stage2.json")
