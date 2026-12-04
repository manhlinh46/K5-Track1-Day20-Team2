"""Compare the five metric decisions using the Stage 2 observation windows."""

import argparse
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from stage2_cleaning import (
    COMMON_END,
    COMMON_START,
    EXCLUDED_GROUPS,
    LOG_FILES,
    NOTEBOOK_START,
    UNCLASSIFIED_GROUP,
    account_groups,
    is_learning_activity,
    notebook_review,
    read_rows,
    video_chat,
)


COMPLETE_COVERAGE = Decimal("0.90")


def activity_dates(logs):
    return {
        (row["ma_hv"], row["thoi_diem_vn"])
        for source, rows in logs.items()
        for row in rows
        if is_learning_activity(source, row)
    }


def clipped_segments(text, duration):
    for segment in text.split(";"):
        if segment:
            start, end = map(Decimal, segment.split("-"))
            start = max(Decimal(0), start)
            end = min(duration, end)
            if start < end:
                yield start, end


def covered_length(segments):
    total = Decimal(0)
    covered_until = Decimal(0)
    for start, end in sorted(segments):
        if end > covered_until:
            total += end - max(covered_until, start)
            covered_until = end
    return total


def compare_video_rules(rows, durations):
    opened = Counter()
    ended = set()
    seeked_to_end = set()
    segments = defaultdict(list)
    for row in rows:
        key = (row["ma_hv"], row["video"])
        event = row["su_kien"]
        duration = durations.get(row["video"], 0)
        if event == "video_opened":
            opened[key] += 1
        elif event == "video_ended":
            ended.add(key)
        elif event == "video_seeked" and duration and row["tua_den_giay"]:
            if Decimal(row["tua_den_giay"]) >= duration * Decimal("0.95"):
                seeked_to_end.add(key)
        elif event == "video_segments_flushed" and duration:
            segments[key].extend(clipped_segments(row["cac_doan_da_xem"], duration))

    eligible = {key for key in opened if durations.get(key[1], 0) > 0}
    complete = {
        key for key in eligible
        if covered_length(segments[key]) >= COMPLETE_COVERAGE * durations[key[1]]
    }
    ended &= eligible
    ended_below_threshold = ended - complete
    return {
        "open_events": sum(opened.values()),
        "opened_pairs": len(opened),
        "unknown_duration_pairs": len(opened) - len(eligible),
        "eligible_pairs": len(eligible),
        "coverage_complete": len(complete),
        "ended": len(ended),
        "ended_below_threshold": len(ended_below_threshold),
        "ended_below_threshold_with_seek": len(ended_below_threshold & seeked_to_end),
        "coverage_complete_without_ended": len(complete - ended),
        "raw_played_over_duration": sum(
            sum(end - start for start, end in segments[key]) > durations[key[1]]
            for key in eligible
        ),
    }


def compare_notebook_rules(active, actions, entries):
    notebook_active = {user for user, time in active if time >= NOTEBOOK_START}
    opened = {
        row["ma_hv"] for row in actions
        if row["su_kien"] == "so_hieu_bai_opened"
    }
    written = {
        row["ma_hv"] for row in entries
        if row["che_do"] == "viet" and row["hoc_vien_viet"].strip()
    }
    reviewed = {row["ma_hv"] for row in actions if notebook_review(row)}
    return {
        "active_since_launch": len(notebook_active),
        "opened": len(opened & notebook_active),
        "written": len(written & notebook_active),
        "reviewed": len(reviewed & notebook_active),
        "written_and_reviewed": len(written & reviewed & notebook_active),
        "writers_outside_active": len(written - notebook_active),
    }


def monday(day):
    return day - timedelta(days=day.weekday())


def compare_return_rules(active, sessions):
    end_exclusive = date.fromisoformat(COMMON_END[:10])
    active_days = defaultdict(set)
    for user, time in active:
        day = date.fromisoformat(time[:10])
        week = monday(day)
        if f"{week} 00:00:00" >= COMMON_START and week + timedelta(days=7) <= end_exclusive:
            active_days[user, week].add(day)
    session_counts = Counter(
        (row["ma_hv"], monday(date.fromisoformat(row["thoi_diem_vn"][:10])))
        for row in sessions if row["su_kien"] == "session_started"
    )
    by_day = {pair for pair, days in active_days.items() if len(days) >= 2}
    by_session = {pair for pair in active_days if session_counts[pair] >= 2}
    return {
        "active_person_weeks": len(active_days),
        "days_rule": len(by_day),
        "sessions_rule": len(by_session),
        "days_rule_only": len(by_day - by_session),
        "sessions_rule_only": len(by_session - by_day),
    }


def report(data_dir):
    groups = account_groups(data_dir)
    retained = {user for user, group in groups.items() if group not in EXCLUDED_GROUPS}
    named = {user for user in retained if groups[user] != UNCLASSIFIED_GROUP}
    logs = {
        source: list(read_rows(data_dir, LOG_FILES[source]))
        for source in ("02", "04", "05", "08")
    }
    activity = activity_dates(logs)
    all_common_users = {
        user for user, time in activity if COMMON_START <= time < COMMON_END
    } & groups.keys()
    active = {
        (user, time) for user, time in activity
        if user in retained and COMMON_START <= time < COMMON_END
    }
    full_export_active = {user for user, _ in activity} & retained
    common_logs = {
        source: [
            row for row in rows if row["ma_hv"] in retained
            and COMMON_START <= row["thoi_diem_vn"] < COMMON_END
        ]
        for source, rows in logs.items()
    }
    duration_rows = read_rows(data_dir, "03_videos.csv")
    durations = {
        row["video"]: Decimal(row["do_dai_giay"])
        for row in duration_rows if row["do_dai_giay"]
    }
    notebook_actions = [
        row for row in common_logs["08"] if row["thoi_diem_vn"] >= NOTEBOOK_START
    ]
    notebook_entries = [
        row for row in read_rows(data_dir, LOG_FILES["07"])
        if row["ma_hv"] in retained and NOTEBOOK_START <= row["tao_luc_vn"] < COMMON_END
    ]
    full_video_chat = {row["ma_hv"] for row in logs["05"] if video_chat(row)} & retained
    latest_sessions = {row["ma_hv"] for row in common_logs["02"]}
    full_sessions = {row["ma_hv"] for row in logs["02"]}
    return {
        "N1": {
            "all_accounts": len(groups),
            "retained_accounts": len(retained),
            "named_retained_accounts": len(named),
            "unfiltered_active": len(all_common_users),
            "filtered_active": len(all_common_users & retained),
            "named_filtered_active": len(all_common_users & named),
        },
        "N2": {
            "common_active": len(all_common_users & retained),
            "full_export_active": len(full_export_active),
            "common_users_with_any_session_log": len(latest_sessions),
            "full_video_chat_without_session_log": len(full_video_chat - full_sessions),
        },
        "N3": compare_video_rules(common_logs["04"], durations),
        "N4": compare_notebook_rules(active, notebook_actions, notebook_entries),
        "N5": compare_return_rules(active, common_logs["02"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "data_dir", type=Path, nargs="?", default=Path(__file__).resolve().parents[2] / "data"
    )
    args = parser.parse_args()
    print(json.dumps(report(args.data_dir), ensure_ascii=False, indent=2))
