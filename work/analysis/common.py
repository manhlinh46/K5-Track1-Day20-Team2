"""Luật chung cho Chặng 2–4. Mọi script import từ đây để cùng một luật.
Chỉ dùng thư viện chuẩn (máy chặn DLL pandas)."""
import csv, os
from collections import defaultdict
from datetime import datetime, date

D = os.environ.get("PRECLASS_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "data"))

# ---- N1 · Lọc tài khoản -------------------------------------------------------
EXCLUDE_GROUPS = {"dev", "labcoach-k3"}          # phương án chọn
EXCLUDE_GROUPS_ALT = {"dev", "labcoach-k3", "(không ghi)"}   # phương án so sánh

# ---- N2 · Khoảng thời gian chung ---------------------------------------------
# 02 từ 25/09, 04 từ 06/10, 05 từ 16/09, 06 từ 07/10 → mọi file "lõi" đều ghi từ 07/10
WIN_START = date(2026, 10, 7)
WIN_END = date(2026, 11, 30)
NOTEBOOK_LAUNCH = date(2026, 11, 17)

# ---- N3 · Xem hết --------------------------------------------------------------
COMPLETE_THRESHOLD = 0.90

BUTTON_PREFIXES = ("giải thích giúp mình đoạn này",)
BUTTON_CONTAINS = ("vì sao mình chọn sai câu này",)


def rows(f):
    with open(os.path.join(D, f), encoding="utf-8-sig", newline="") as fh:
        yield from csv.DictReader(fh)


def ts(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def is_button(text):
    t = (text or "").strip().lower()
    return t.startswith(BUTTON_PREFIXES) or any(c in t for c in BUTTON_CONTAINS)


def merge(iv):
    """Gộp các đoạn [a,b] chồng nhau. Trả về list đoạn rời nhau."""
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def covered(iv, dur):
    """Số giây khác nhau đã phát, cắt trong [0, dur]. Đoạn xem lại chỉ tính 1 lần."""
    return sum(max(0, min(b, dur) - max(a, 0)) for a, b in merge(iv))


def parse_segments(s):
    out = []
    for p in (s or "").split(";"):
        p = p.strip()
        if not p:
            continue
        a, b = p.split("-")
        a, b = float(a), float(b)
        if b > a:
            out.append((a, b))
    return out


def load():
    """Đọc toàn bộ data một lần, gắn sẵn thời gian và nhóm lớp."""
    L = {r["ma_hv"]: r for r in rows("01_learners.csv")}
    S = [dict(r, t=ts(r["thoi_diem_vn"])) for r in rows("02_app_sessions.csv")]
    VID = {r["video"]: r for r in rows("03_videos.csv")}
    V = [dict(r, t=ts(r["thoi_diem_vn"])) for r in rows("04_video_events.csv")]
    C = [dict(r, t=ts(r["thoi_diem_vn"]), btn=is_button(r["cau_hoc_vien_viet"])) for r in rows("05_tutor_chat.csv")]
    A = [dict(r, t=ts(r["thoi_diem_vn"])) for r in rows("06_ai_classmate_messages.csv")]
    NE = [dict(r, t=ts(r["tao_luc_vn"])) for r in rows("07_notebook_entries.csv")]
    NV = [dict(r, t=ts(r["thoi_diem_vn"])) for r in rows("08_notebook_events.csv")]
    return dict(L=L, S=S, VID=VID, V=V, C=C, A=A, NE=NE, NV=NV)


def real_users(L, exclude=EXCLUDE_GROUPS):
    return {u for u, r in L.items() if r["nhom_lop"] not in exclude}


def traces(data, users, start=None, end=None, files=("S", "V", "C", "A", "NE", "NV")):
    """(ma_hv, datetime, file) của mọi dấu vết, lọc theo người và khoảng ngày."""
    out = []
    for k in files:
        for r in data[k]:
            if r["ma_hv"] not in users:
                continue
            d = r["t"].date()
            if start and d < start:
                continue
            if end and d > end:
                continue
            out.append((r["ma_hv"], r["t"], k))
    return out


def pair_coverage(V, VID, users=None):
    """Mỗi cặp người×video: giây đã phát (gộp trùng), giây cộng thẳng, có video_ended, độ dài."""
    seg = defaultdict(list); ended = set(); opened = set(); first_open = {}
    for r in V:
        if users is not None and r["ma_hv"] not in users:
            continue
        k = (r["ma_hv"], r["video"])
        if r["su_kien"] == "video_opened":
            opened.add(k)
            first_open[k] = min(first_open.get(k, r["t"]), r["t"])
        elif r["su_kien"] == "video_ended":
            ended.add(k)
        elif r["su_kien"] == "video_segments_flushed":
            seg[k] += parse_segments(r["cac_doan_da_xem"])
    out = {}
    for k in opened | set(seg) | ended:
        v = VID.get(k[1])
        dur = float(v["do_dai_giay"]) if v and v["do_dai_giay"] else None
        out[k] = dict(
            dur=dur,
            uniq=covered(seg[k], dur) if dur else None,
            raw=sum(b - a for a, b in seg[k]),
            ended=k in ended,
            opened=k in opened,
            segs=seg[k],
            first=first_open.get(k),
            ngay_hoc=int(v["ngay_hoc"]) if v else None,
        )
    return out


def pct(a, b):
    return f"{a/b:.1%}" if b else "n/a"
