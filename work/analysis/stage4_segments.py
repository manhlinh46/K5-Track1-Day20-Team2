"""Aggregate Chặng 4 using the account, activity and video rules from Chặng 2."""

import json
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path
from statistics import median

from common import (
    COMPLETE_THRESHOLD,
    NOTEBOOK_LAUNCH,
    WIN_END,
    WIN_START,
    load,
    pair_coverage,
    real_users,
    traces,
)


PROFILES = ("HV2F457E", "HV2CCF09", "HVFE6ABE", "HV7136A2")
WEEK = timedelta(days=7)


def week_start(day):
    return day - timedelta(days=day.weekday())


def completed_video(pair):
    return bool(pair["dur"] and pair["uniq"] / pair["dur"] >= COMPLETE_THRESHOLD)


def first_week_retention(data, active, chat):
    learning_days = defaultdict(set)
    for user, timestamp, _ in traces(data, active, WIN_START, WIN_END, ("V", "C", "NE", "NV")):
        learning_days[user].add(timestamp.date())
    typed_weeks = {
        (row["ma_hv"], week_start(row["t"].date())) for row in chat if not row["btn"]
    }
    result = {
        days: {exposure: {"people": 0, "returned": 0} for exposure in ("typed", "no_typed")}
        for days in ("one_day", "two_plus_days")
    }
    for user, dates in learning_days.items():
        first = week_start(min(dates))
        following = first + WEEK
        if first < WIN_START or following + timedelta(days=6) > WIN_END:
            continue
        first_days = sum(day < following for day in dates)
        activity = "two_plus_days" if first_days >= 2 else "one_day"
        exposure = "typed" if (user, first) in typed_weeks else "no_typed"
        totals = result[activity][exposure]
        totals["people"] += 1
        totals["returned"] += any(following <= day < following + WEEK for day in dates)
    return result


def analyze(data):
    eligible = real_users(data["L"])
    days = defaultdict(set)
    for user, timestamp, _ in traces(data, eligible, WIN_START, WIN_END):
        days[user].add(timestamp.date())
    active = set(days)

    def in_window(row, start=WIN_START):
        return row["ma_hv"] in active and start <= row["t"].date() <= WIN_END

    weeks = {user: {week_start(day) for day in dates} for user, dates in days.items()}
    regular = {user for user in active if len(days[user]) >= 4 and len(weeks[user]) >= 2}
    chat = [row for row in data["C"] if in_window(row)]
    typed = Counter(row["ma_hv"] for row in chat if not row["btn"])
    buttons = Counter(row["ma_hv"] for row in chat if row["btn"])
    replies = Counter(
        row["ma_hv"] for row in chat
        if not row["btn"] and row["kenh"] == "video_discussion_reply" and row["kieu"] == "reply"
    )
    notes = [row for row in data["NE"] if in_window(row, NOTEBOOK_LAUNCH)]
    entries = Counter(row["ma_hv"] for row in notes)
    opens = Counter(
        row["ma_hv"] for row in data["NV"]
        if in_window(row, NOTEBOOK_LAUNCH) and row["su_kien"] == "so_hieu_bai_opened"
    )
    reviews = Counter()
    for row in notes:
        reviews[row["ma_hv"]] += int(row["so_lan_nho_nhan_xet"] or 0)
    post_launch = {user for user, dates in days.items() if max(dates) >= NOTEBOOK_LAUNCH}
    video = [row for row in data["V"] if in_window(row)]
    pairs = pair_coverage(video, data["VID"])
    completed_pairs = {key for key, pair in pairs.items() if completed_video(pair)}
    completes = Counter(user for user, _ in completed_pairs)
    pro = {user for user in regular if typed[user] >= 5 or replies[user] >= 2 or entries[user] >= 1}
    tab_switch_pairs = {
        (row["ma_hv"], row["video"]) for row in video
        if row["su_kien"] == "video_segments_flushed"
        and (row["ly_do_ghi"] == "hidden" or int(row["so_lan_chuyen_tab"] or 0) > 0)
    }

    def metrics(group):
        return {
            "people": len(group),
            "median_days": median(len(days[user]) for user in group) if group else 0,
            "video_people": sum(bool(completes[user]) for user in group),
            "videos_completed": sum(completes[user] for user in group),
            "ai_people": sum(bool(typed[user]) for user in group),
            "ai_typed": sum(typed[user] for user in group),
            "ai_replies": sum(replies[user] for user in group),
            "ai_reply_people": sum(bool(replies[user]) for user in group),
            "note_eligible": len(group & post_launch),
            "note_openers": sum(bool(opens[user]) for user in group),
            "note_writers": sum(bool(entries[user]) for user in group),
            "note_entries": sum(entries[user] for user in group),
        }

    groups = [
        {"name": "Ghé qua", **metrics(active - regular)},
        {"name": "Học đều", **metrics(regular - pro)},
        {"name": "Học chủ động", **metrics(pro)},
    ]
    audit = {
        "pro_classes": Counter(data["L"][user]["nhom_lop"] for user in pro),
        "pro_button_only": sum(bool(buttons[user]) and not typed[user] for user in pro),
        "pro_without_video_completion": sum(not completes[user] for user in pro),
        "pro_ended_below_threshold": sum(
            pair["ended"] and bool(pair["dur"]) and not completed_video(pair)
            for (user, _), pair in pairs.items() if user in pro
        ),
        "pro_completed_pairs_with_tab_switch": sum(
            user in pro for user, _ in completed_pairs & tab_switch_pairs
        ),
        "pro_people_completed_without_tab_switch": len({
            user for user, _ in completed_pairs - tab_switch_pairs if user in pro
        }),
    }
    comparison = {
        "typed": metrics({user for user in regular if typed[user]}),
        "no_typed": metrics({user for user in regular if not typed[user]}),
    }

    profiles = {}
    for user in PROFILES:
        if user not in pro:
            continue
        full_chat = sorted((row for row in data["C"] if row["ma_hv"] == user), key=lambda r: r["t"])
        full_video = [row for row in data["V"] if row["ma_hv"] == user]
        all_pairs = pair_coverage(full_video, data["VID"])
        notebook_events = [row for row in data["NV"] if row["ma_hv"] == user]
        positions = [float(row["vi_tri_trong_video_giay"]) for row in full_chat if row["vi_tri_trong_video_giay"]]
        profiles[user] = {
            "class": data["L"][user]["nhom_lop"],
            "days": len(days[user]),
            "weeks": len(weeks[user]),
            "dates": sorted(day.isoformat() for day in days[user]),
            "periods": Counter(
                "00–05" if timestamp.hour < 6 else "06–11" if timestamp.hour < 12
                else "12–17" if timestamp.hour < 18 else "18–23"
                for _, timestamp, _ in traces(data, {user}, WIN_START, WIN_END)
                if timestamp.date() in days[user]
            ),
            "typed": typed[user],
            "replies": replies[user],
            "videos_completed": completes[user],
            "video_events_all": len(full_video),
            "video_pairs_all": len(all_pairs),
            "videos_completed_all": sum(completed_video(pair) for pair in all_pairs.values()),
            "chat_total": len(full_chat),
            "chat_days": Counter(row["ngay_hoc"] for row in full_chat),
            "position_count": len(positions),
            "position_median_seconds": median(positions) if positions else None,
            "entries": entries[user],
            "opens": opens[user],
            "review_requests": reviews[user],
            "notebook_events": Counter(row["su_kien"] for row in notebook_events),
        }
    return {
        "active": len(active),
        "groups": groups,
        "all": metrics(active),
        "audit": audit,
        "regular_comparison": comparison,
        "first_week_retention": first_week_retention(data, active, chat),
        "profiles": profiles,
    }


if __name__ == "__main__":
    result = analyze(load())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    target = Path(__file__).resolve().parent / "out" / "partC.json"
    dashboard_data = {"active": result["active"], "groups": result["groups"]}
    target.write_text(json.dumps(dashboard_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
