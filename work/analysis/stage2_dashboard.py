"""Dựng work/dashboard/dashboard.html từ out/stage2.json + out/partB.json (+ out/partC.json nếu có).
File HTML chỉ chứa số đã tổng hợp, không có chữ người học."""
import csv, json, os, html
from collections import Counter
R = json.load(open("out/stage2.json", encoding="utf-8"))
B = json.load(open("out/partB.json", encoding="utf-8"))
Cp = json.load(open("out/partC.json", encoding="utf-8")) if os.path.exists("out/partC.json") else None
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GRID, AX, T2 = "#e6e6e6", "#999", "#666"
e = html.escape
def f1(x): return f"{x:.1%}".replace(".", ",")
def n(x): return f"{x:,}".replace(",", ".")

# ---------- thẻ KPI ----------
ns = R["north_star"]
w9, w16, w23 = (ns[k] for k in ("2026-11-09", "2026-11-16", "2026-11-23"))
r1 = R["retention"]["1"]; a = R["activation"]; n3 = R["N3"]; ai = R["N2"]["ai"]; n4 = R["N4"]; g = R["guardrail"]
started = n3["pairs"] - B["no_play_pairs"]
cards = [
 ("North Star · Bài đạt ngưỡng video / người / tuần", f"{w16['lessons']/w16['active']:.2f}".replace(".", ","),
  f"Tuần 16/11: {w16['lessons']}/{w16['active']} · tuần 09/11: {w9['lessons']/w9['active']:.2f} · tuần 23/11: {w23['lessons']/w23['active']:.2f}".replace(".", ","),
  "Tính bài ở tuần người học lần đầu xem hết ≥50% số video có độ dài của bài. Mẫu số: người có hành vi học trong tuần", "Outcome (gần)",
  f"Canh chừng: {g['with_self']}/{g['lessons']} ({f1(g['with_self']/g['lessons'])}) bài đạt ngưỡng kèm tin tự viết hoặc ý trong sổ"),
 ("Xem hết video", f1(n3["chosen"][0] / n3["pairs"]), f"{n(n3['chosen'][0])} / {n(n3['pairs'])} cặp người×video · nếu chỉ tính cặp đã bấm phát: {f1(n3['chosen'][0]/started)}",
  "Phần thật sự phát (gộp đoạn trùng) ≥90% độ dài. Mẫu số: cặp người×video đã mở", "Outcome (gần)",
  f"Luật “có video_ended”: {f1(n3['ended'][1])} · {n(n3['ended_but_lt90'])} cặp có ended mà phát <90%"),
 ("Activation trong 7 ngày", f1(a["from_first"] / a["base"]), f"{a['from_first']} / {a['base']} người · nếu tính từ ngày tạo tài khoản: {f1(a['from_created']/a['base'])}",
  "Độ phủ phát lần đầu đạt ≥90% ở ít nhất 1 video trong 7 ngày từ lần học đầu. Mẫu số: người có dấu vết học và đủ 7 ngày theo dõi", "Outcome (gần)", ""),
 ("Học lại tuần kế tiếp (retention tuần 1)", f1(r1["learn"] / r1["base"]), f"{r1['learn']} / {r1['base']} người · tuần 2: {f1(R['retention']['2']['learn']/R['retention']['2']['base'])}",
  "Có hành vi học (video, chat, sổ) ở tuần lịch ngay sau tuần học đầu tiên. Mẫu số: người có tuần đầu ≤ 16/11", "Outcome",
  f"Nếu đếm theo phiên 02: {f1(r1['sess']/r1['base'])}"),
 ("Dùng trợ giảng AI (tự viết)", f1(ai["A_self"] / R["N2"]["A"]), f"{ai['A_self']} / {R['N2']['A']} người hoạt động · kể cả tin bấm nút: {f1(ai['A_any']/R['N2']['A'])}",
  "Gửi ≥1 tin tự viết. Bỏ mẫu do nút sinh, giữ tin cộc lốc trong bộ đếm Chặng 2. Mẫu số: người hoạt động 07/10–30/11", "Output", ""),
 ("Viết Sổ hiểu bài", f1(n4["writers"] / n4["active_post"]), f"{n4['writers']} / {n4['active_post']} người hoạt động từ 17/11 · mở sổ: {f1(n4['openers']/n4['active_post'])}",
  "Viết ≥1 ý chính trong sổ. Mẫu số: người hoạt động từ ngày ra mắt 17/11", "Outcome (gần)",
  f"Viết lại sau nhận xét: {n4['rewrite']} người"),
]
def card(c):
    t, v, cmp_, d, kind, extra = c
    col = BLUE if kind.startswith("Outcome") else T2
    return f"""<div class="card"><div class="ct">{e(t)}</div><div class="cv">{e(v)}</div>
<div class="cc">{e(cmp_)}</div><div class="cd">{e(d)}</div>
<div class="ck"><span class="tag" style="border-color:{col};color:{col}">{e(kind)}</span> {e(extra)}</div></div>"""

# ---------- tiện ích SVG ----------
def frame(W, H, m, xt, yt, xl, yl, body, xlab="", ylab=""):
    l, r_, t, b = m
    s = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">']
    for y, lab in yt:
        s.append(f'<line x1="{l}" x2="{W-r_}" y1="{y}" y2="{y}" stroke="{GRID}"/><text x="{l-6}" y="{y+4}" class="tk" text-anchor="end">{lab}</text>')
    for x, lab in xt:
        s.append(f'<text x="{x}" y="{H-b+16}" class="tk" text-anchor="middle">{lab}</text>')
    s.append(f'<line x1="{l}" x2="{W-r_}" y1="{H-b}" y2="{H-b}" stroke="{AX}"/>')
    s += body
    if xlab: s.append(f'<text x="{(l+W-r_)/2}" y="{H-4}" class="al" text-anchor="middle">{xlab}</text>')
    if ylab: s.append(f'<text x="12" y="{t-18}" class="al">{ylab}</text>')
    s.append("</svg>"); return "\n".join(s)

# B1 · đường còn đang xem
def chart_dropoff():
    W, H, m = 560, 270, (46, 16, 34, 40); l, r_, t, b = m
    xs, ns_, base = B["dropoff"]["x"], B["dropoff"]["n"], B["dropoff"]["base"]
    X = lambda x: l + x / 100 * (W - l - r_); Y = lambda p: t + (1 - p) * (H - t - b)
    pts = [(X(0), Y(1.0))] + [(X(x), Y(c / base)) for x, c in zip(xs, ns_)]
    body = [f'<polyline fill="none" stroke="{BLUE}" stroke-width="2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>']
    body.append(f'<circle cx="{X(0)}" cy="{Y(1)}" r="4" fill="{BLUE}" stroke="#fff" stroke-width="2"><title>Đã mở: {base} cặp (100%)</title></circle>')
    for x, c in zip(xs, ns_):
        threshold = "có phát" if x == 0 else f"phát tới ít nhất {min(x, 99.5):g}% độ dài"
        body.append(f'<circle cx="{X(x):.1f}" cy="{Y(c/base):.1f}" r="8" fill="transparent"><title>{threshold}: {c} cặp ({f1(c/base)})</title></circle>')
    body.append(f'<text x="{X(0)+8}" y="{Y(1)+4}" class="lb">mở video: 100%</text>')
    body.append(f'<text x="{X(0)+8}" y="{Y(ns_[0]/base)-10}" class="lb">có phát: {f1(ns_[0]/base)}</text>')
    body.append(f'<text x="{X(100)-4}" y="{Y(ns_[-1]/base)+18}" class="lb" text-anchor="end">phát gần cuối: {f1(ns_[-1]/base)}</text>')
    yt = [(Y(p), f"{int(p*100)}%") for p in (0, .25, .5, .75, 1)]
    xt = [(X(x), f"{x}%") for x in (0, 25, 50, 75, 100)]
    return frame(W, H, m, xt, yt, "", "", body, "vị trí trong video (% độ dài)", "% cặp người×video đã mở")

def bars(items, W=360, H=200, color=BLUE, ylab="", fmt=lambda v: f"{v:.0%}", vmax=1.0):
    m = (40, 10, 40, 40); l, r_, t, b = m
    bw = (W - l - r_) / len(items)
    Y = lambda v: t + (1 - v / vmax) * (H - t - b)
    body = []
    for i, (lab, v, tip) in enumerate(items):
        x = l + i * bw + 4; w = bw - 8; y = Y(v); h = H - b - y
        body.append(f'<path d="M{x},{H-b} V{y+4} Q{x},{y} {x+4},{y} H{x+w-4} Q{x+w},{y} {x+w},{y+4} V{H-b} Z" fill="{color}"><title>{e(tip)}</title></path>')
        body.append(f'<text x="{x+w/2}" y="{y-5}" class="lb" text-anchor="middle">{fmt(v)}</text>')
        body.append(f'<text x="{x+w/2}" y="{H-b+16}" class="tk" text-anchor="middle">{e(lab)}</text>')
    yt = [(Y(p * vmax), fmt(p * vmax)) for p in (0, .5, 1)]
    return frame(W, H, m, [], yt, "", "", body, "", ylab)

def chart_length():
    it = [(k, a_ / b_, f"{k}: {a_}/{b_} cặp đã bấm phát xem hết") for k, (a_, b_) in B["H2"].items()]
    return bars(it, ylab="% xem hết (trong cặp đã bấm phát)")


def chart_chat_depth():
    label_file = "../3-labeling/labels.csv"
    if not os.path.exists(label_file):
        return ""
    with open(label_file, encoding="utf-8-sig", newline="") as stream:
        counts = Counter(row["nhan_A"] for row in csv.DictReader(stream))
    total = sum(counts.values())
    if not total:
        return ""
    labels = {
        "coc_loc": "Cộc lốc", "ngoai_bai": "Ngoài bài", "bam_nut": "Bấm nút",
        "dap_ngan": "Đáp ngắn", "tu_hoi": "Tự hỏi", "hoi_sau": "Hỏi sâu",
        "neu_y_rieng": "Nêu ý riêng",
    }
    items = [(name, counts[code] / total, f"{name} · {counts[code]}/{total} tin")
             for code, name in labels.items()]
    ceiling = max(0.5, max(counts.values()) / total * 1.1)
    return (
        f'<div style="margin-top:10px"><h3>Mức chủ động trong {total} tin</h3>'
        '<div class="q">Mẫu ngẫu nhiên sau lọc tài khoản · nhãn A từ EmbeddingGemma 2</div>'
        f'{bars(items, W=555, H=170, color=AQUA, fmt=f1, vmax=ceiling)}</div>'
    )

# B2 · số tin theo nhóm 30 giây trong video
def chart_ai():
    W, H, m = 560, 310, (46, 16, 34, 40); l, r_, t, b = m
    bins = B["ai_position_bins"]
    days = sorted({d["day"] for d in bins})
    XM = 600
    X = lambda x: l + min(x, XM) / XM * (W - l - r_)
    Y = lambda d: t + days.index(d) / max(1, len(days) - 1) * (H - t - b - 8)
    body = []
    biggest = max((d["count"] for d in bins), default=1)
    for d in bins:
        c = ORANGE if d["button"] else BLUE
        second = d["second"]
        time_bin = f"{second}–{second + 29} giây" if second < XM else "từ 600 giây"
        x = X(second + 15) + (4 if d["button"] else -4)
        radius = 2 + 8 * (d["count"] / biggest) ** 0.5
        body.append(f'<circle cx="{x:.1f}" cy="{Y(d["day"]):.1f}" r="{radius:.1f}" fill="{c}" fill-opacity=".65"><title>Ngày học {d["day"]}, {time_bin} · {d["count"]} tin {"bấm nút" if d["button"] else "tự viết"}</title></circle>')
    yt = [(Y(d), f"N{d}") for d in days]
    xt = [(X(x), f"{x}s" if x < XM else "≥600s") for x in (0, 150, 300, 450, 600)]
    return frame(W, H, m, xt, yt, "", "", body, "vị trí trong video khi gửi tin (giây)", "ngày học")

def chart_hours():
    hrs = B["ai_hours"]; mx = max(h[0] for h in hrs)
    it = [(str(h) if h % 3 == 0 else "", v[0], f"{h}h: {v[0]} tin tự viết, {v[1]} tin bấm nút") for h, v in enumerate(hrs)]
    return bars(it, W=560, H=180, ylab="số tin tự viết theo giờ", fmt=lambda v: f"{v:.0f}" if v >= mx * .6 else "", vmax=mx)

# B3 · sổ theo ngày
def chart_notebook():
    nd = B["notebook_daily"]; W, H, m = 560, 250, (40, 110, 34, 40); l, r_, t, b = m
    k = len(nd["days"]); mx = max(nd["opened"])
    X = lambda i: l + i / (k - 1) * (W - l - r_); Y = lambda v: t + (1 - v / mx) * (H - t - b)
    body = []; last_y = -99
    for key, col, name in (("opened", BLUE, "mở sổ"), ("wrote", ORANGE, "được nhận xét"), ("rewrote", AQUA, "nhờ nhận xét lần ≥2")):
        vs = nd[key]
        body.append(f'<polyline fill="none" stroke="{col}" stroke-width="2" points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vs))}"/>')
        for i, v in enumerate(vs):
            body.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" fill="{col}" stroke="#fff" stroke-width="2"><title>{nd["days"][i][5:]}: {v} người {name}</title></circle>')
        ly = max(Y(vs[-1]) + 4, last_y + 13); last_y = ly
        body.append(f'<text x="{X(k-1)+8}" y="{ly}" class="lb">{name}</text>')
    yt = [(Y(v), str(v)) for v in (0, mx // 2, mx)]
    xt = [(X(i), nd["days"][i][8:] + "/11") for i in range(0, k, 2)]
    return frame(W, H, m, xt, yt, "", "", body, "ngày (từ 17/11)", "số người / ngày")

nf = B["notebook_funnel"]
funnel = bars([("hoạt động", 1.0, f"{nf['active_post']} người hoạt động từ 17/11"),
               ("mở sổ", nf["opened"] / nf["active_post"], f"{nf['opened']} người"),
               ("viết ≥1 ý", nf["wrote"] / nf["active_post"], f"{nf['wrote']} người"),
               ("viết lại", nf["rewrote"] / nf["active_post"], f"{nf['rewrote']} người")],
              ylab=f"% trên {nf['active_post']} người hoạt động từ 17/11")

partC = '<p class="note">Điền ở Chặng 4.</p>'
if Cp:
    def count_rate(count, total):
        return f"{count}/{total} ({f1(count/total)})" if total else "—"

    segment_rows = []
    for group in Cp["groups"]:
        people = group["people"]
        video_mean = f'{group["videos_completed"]/people:.1f}'.replace(".", ",") if people else "—"
        segment_rows.append(
            f'<tr><th scope="row">{e(group["name"])}</th>'
            f'<td>{count_rate(people, Cp["active"])}</td>'
            f'<td>{count_rate(group["video_people"], people)}'
            f'<div class="cd">{video_mean} video/người</div></td>'
            f'<td>{count_rate(group["ai_people"], people)}'
            f'<div class="cd">{group["ai_replies"]} lượt trả lời bạn học AI</div></td>'
            f'<td>{count_rate(group["note_writers"], group["note_eligible"])}'
            f'<div class="cd">{group["note_openers"]} người mở sổ</div></td></tr>'
        )

    partC = (
        '<p class="note">Học đều cần ≥4 ngày hoạt động trải qua ≥2 tuần lịch. '
        'Trong nhóm đạt nhịp này, học chủ động cần ≥5 tin tự viết, ≥2 lượt trả lời bạn học AI hoặc ≥1 ý trong sổ. '
        'Ghé qua gồm những người chưa đạt nhịp này.</p>'
        '<table class="segments"><thead><tr><th scope="col">Nhóm</th><th scope="col">Người hoạt động</th>'
        '<th scope="col">Xem hết ≥1 video</th><th scope="col">Tự viết ≥1 tin cho AI</th>'
        '<th scope="col">Viết ≥1 ý trong sổ</th></tr></thead>'
        f'<tbody>{"".join(segment_rows)}</tbody></table>'
        '<p class="note">Mẫu số video và AI là số người trong từng nhóm. '
        'Mẫu số Sổ hiểu bài chỉ gồm người trong nhóm còn hoạt động từ 17/11. '
        'Tin tự viết bỏ tin do nút sinh.</p>'
    )

pre = B["pre_class"]; pt = sum(pre.values())
HTML = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Preclass · Dashboard</title>
<style>
body{{font-family:Segoe UI,system-ui,sans-serif;margin:0;background:#f6f6f6;color:#191919}}
.wrap{{width:1240px;margin:0 auto;padding:24px}}
h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:17px;margin:28px 0 4px}} h3{{font-size:14px;margin:0 0 2px}}
.sub{{color:{T2};font-size:13px;margin-bottom:12px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.card{{background:#fff;border-radius:8px;padding:14px 16px;border:1px solid #e3e3e3}}
.ct{{font-size:13px;font-weight:600}} .cv{{font-size:34px;font-weight:700;margin:4px 0}}
.cc{{font-size:12.5px}} .cd{{font-size:12px;color:{T2};margin-top:6px}} .ck{{font-size:12px;color:{T2};margin-top:6px}}
.tag{{border:1px solid;border-radius:10px;padding:0 6px;font-size:11px;font-weight:600}}
.panel{{background:#fff;border:1px solid #e3e3e3;border-radius:8px;padding:14px 16px}}
.two{{display:grid;grid-template-columns:580px 1fr;gap:12px;align-items:start}}
.q{{font-size:13px;color:{T2};margin-bottom:6px}} .tk{{font-size:11px;fill:{T2}}} .al{{font-size:11px;fill:{T2}}} .lb{{font-size:11.5px;fill:#191919}}
.lg{{font-size:12px;color:{T2}}} .sw{{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 4px 0 10px;vertical-align:-1px}}
.note{{font-size:12.5px;color:#333;line-height:1.45}} table{{border-collapse:collapse;font-size:12.5px}} td,th{{border-bottom:1px solid #eee;padding:4px 8px;text-align:right}} th:first-child,td:first-child{{text-align:left}}
.segments{{width:100%}} .segments th,.segments td{{padding:9px 10px;vertical-align:top}}
</style></head><body><div class="wrap">
<h1>Preclass có giúp người học hiểu bài trước buổi lớp không?</h1>
<div class="sub">Log 07/10–30/11/2026 (khoảng mọi file lõi đều ghi) · đã bỏ nhóm <b>dev</b> (5) và <b>labcoach-k3</b> (21) · {n(R['N2']['A'])} người hoạt động / {n(R['N1']['chosen']['accounts'])} tài khoản ({f1(R['N2']['A_share'])}) · tin bấm nút <b>không</b> tính là “dùng AI”</div>

<h2>A · Tổng quan</h2><div class="grid">{''.join(card(c) for c in cards)}</div>

<h2>B · Theo tính năng</h2>
<div class="panel"><h3>Video · Người học bỏ dở ở đâu?</h3>
<div class="two"><div><div class="q">Trong các cặp người×video đã mở, bao nhiêu % còn phát tới mốc x% độ dài</div>{chart_dropoff()}</div>
<div><div class="q">Video càng dài, càng ít người xem hết (chỉ tính cặp đã bấm phát)</div>{chart_length()}
<p class="note"><b>Đọc:</b> {n(B['no_play_pairs'])}/{n(n3['pairs'])} cặp ({f1(B['no_play_pairs']/n3['pairs'])}) mở video mà không phát giây nào. Đường bên trái đo mốc xa nhất đã phát, kể cả trường hợp tua. Trong các cặp có phát, {f1(n3['chosen'][0]/started)} đạt độ phủ ≥90%. Video ≥7 phút có {f1(B['H2']['≥7 phút'][0]/B['H2']['≥7 phút'][1])} đạt luật này.</p></div></div></div>

<div class="panel" style="margin-top:12px"><h3>Trợ giảng AI · Người học hỏi lúc nào, ở đoạn nào của bài?</h3>
<div class="two"><div><div class="q">Chấm lớn hơn ứng với nhiều tin hơn trong khoảng 30 giây. <span class="sw" style="background:{BLUE}"></span>tự viết <span class="sw" style="background:{ORANGE}"></span>bấm nút ({B['ai_msgs']['btn']}/{B['ai_msgs']['total']} tin)</div>{chart_ai()}</div>
<div><div class="q">Giờ trong ngày (tin tự viết)</div>{chart_hours()}
<p class="note"><b>Đọc:</b> tin tự viết dồn ở <b>ngày học 1</b> ({B['ai_by_day'].get('1',0)} tin) và ở <b>đầu video</b>: một phần tư số tin gửi trong 8 giây đầu, trung vị ở giây {B['ai_pos_self_quartiles'][1]:.0f}. Từ ngày học 10 trở đi gần như không ai hỏi. Giờ cao điểm 9h và 14h–15h. {B['ai_scatter_missing']} tin không có vị trí, không vẽ được. Cột video ở file 05 không nối được với mã video ở file 04, nên trục là giây, không phải %.</p></div></div>{chart_chat_depth()}</div>

<div class="panel" style="margin-top:12px"><h3>Sổ hiểu bài · Từ 17/11, ai dùng, dùng tới đâu?</h3>
<div class="two"><div><div class="q">Số người mỗi ngày: mở sổ, được Snoop nhận xét, nhờ nhận xét lần ≥2</div>{chart_notebook()}</div>
<div><div class="q">Phễu từ người hoạt động tới viết lại</div>{funnel}
<p class="note"><b>Đọc:</b> {nf['opened']} người mở sổ nhưng chỉ {nf['wrote']} người viết ({f1(nf['wrote']/nf['opened'])} số người mở). Trong số người viết, {nf['rewrote']} người nhờ nhận xét lại. Gần như toàn bộ người viết thuộc AI20K Level 3-4. Đỉnh ngày 27/11 có {max(B['notebook_daily']['opened'])} người mở sổ, cần hỏi đội sản phẩm hôm đó có nhắc trên lớp không.</p></div></div></div>

<h2>C · Phân nhóm người dùng</h2><div class="panel">{partC}</div>
<p class="sub" style="margin-top:16px">Nguồn: <code>work/analysis/</code> (stage2_metrics.py, stage2_partB.py, stage4_segments.py). “Học trước”: lần mở đầu tiên bài N trước ngày đỉnh của bài N trong nhóm lớp = {f1(pre.get('truoc',0)/pt)}, đúng ngày đỉnh {f1(pre.get('dung',0)/pt)}, sau {f1(pre.get('sau',0)/pt)} ({n(pt)} cặp người×bài).</p>
</div></body></html>"""
os.makedirs("../dashboard", exist_ok=True)
open("../dashboard/dashboard.html", "w", encoding="utf-8").write(HTML)
print("→ ../dashboard/dashboard.html", len(HTML))
