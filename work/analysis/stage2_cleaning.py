"""Calculate the account and observation-window comparisons for Stage 2."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


COMMON_START = "2026-10-06 02:06:13"
NOTEBOOK_START = "2026-11-17 00:00:00"
COMMON_END = "2026-11-30 00:00:00"
EXCLUDED_GROUPS = {"dev", "labcoach-k3"}
UNCLASSIFIED_GROUP = "(không ghi)"
LOG_FILES = {
    "02": "02_app_sessions.csv",
    "04": "04_video_events.csv",
    "05": "05_tutor_chat.csv",
    "06": "06_ai_classmate_messages.csv",
    "07": "07_notebook_entries.csv",
    "08": "08_notebook_events.csv",
}
VIDEO_CHANNELS = {"video_question", "video_discussion_reply"}
VALID_LESSONS = {str(day) for day in range(1, 29)}


def read_rows(data_dir, filename):
    with (data_dir / filename).open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def account_groups(data_dir):
    groups = {}
    for row in read_rows(data_dir, "01_learners.csv"):
        learner = row["ma_hv"]
        if not learner or learner in groups:
            raise ValueError(f"Missing or duplicate learner ID: {learner!r}")
        groups[learner] = row["nhom_lop"].strip() or UNCLASSIFIED_GROUP
    return groups


def has_played_segment(row):
    for segment in row["cac_doan_da_xem"].split(";"):
        if segment:
            start, end = map(float, segment.split("-"))
            if end > max(0, start):
                return True
    return False


def video_chat(row):
    return row["kenh"] in VIDEO_CHANNELS and row["ngay_hoc"] in VALID_LESSONS


def notebook_review(row):
    return row["su_kien"] == "so_hieu_bai_reviewed" and row["che_do"] == "viet"


def is_learning_activity(source, row):
    if source == "02":
        return row["su_kien"] == "view_opened" and row["man_hinh"] == "classroom"
    if source == "04":
        return row["su_kien"] == "video_opened" or (
            row["su_kien"] == "video_segments_flushed" and has_played_segment(row)
        )
    if source == "05":
        return video_chat(row)
    if source == "08":
        return row["su_kien"] == "so_hieu_bai_opened" or notebook_review(row)
    return False


def assign_users(logs):
    users = defaultdict(set)
    for source, rows in logs.items():
        for row in rows:
            learner = row["ma_hv"]
            users["any_trace"].add(learner)
            if source in {"06", "07"}:
                continue
            timestamp = row["thoi_diem_vn"]
            if not COMMON_START <= timestamp < COMMON_END:
                continue
            if source == "02":
                users["session_log"].add(learner)
            if is_learning_activity(source, row):
                users["active"].add(learner)
                if timestamp >= NOTEBOOK_START:
                    users["active_since_notebook"].add(learner)
            if source == "04" and row["su_kien"] == "video_opened":
                users["video_openers"].add(learner)
            if source == "05" and video_chat(row):
                users["video_chat"].add(learner)
            if source == "08" and timestamp >= NOTEBOOK_START and notebook_review(row):
                users["notebook_review"].add(learner)
    users["video_chat_without_session_log"] = users["video_chat"] - users["session_log"]
    return users


def summary(accounts, users):
    counts = {
        key: len(accounts & users[key])
        for key in (
            "any_trace", "active", "video_openers", "video_chat",
            "active_since_notebook", "notebook_review", "video_chat_without_session_log",
        )
    }
    return {"accounts": len(accounts), "no_trace": len(accounts) - counts["any_trace"], **counts}


def report(data_dir):
    groups = account_groups(data_dir)
    accounts = set(groups)
    logs = {
        source: list(read_rows(data_dir, filename))
        for source, filename in LOG_FILES.items()
    }
    coverage = {}
    for source, rows in logs.items():
        date_column = "tao_luc_vn" if source == "07" else "thoi_diem_vn"
        times = [row[date_column] for row in rows if row[date_column]]
        coverage[source] = {
            "first": min(times),
            "last": max(times),
            "unmatched_users": len({row["ma_hv"] for row in rows} - accounts),
        }

    users = assign_users(logs)
    retained = {user for user, group in groups.items() if group not in EXCLUDED_GROUPS}
    grouped_users = defaultdict(set)
    for user, group in groups.items():
        grouped_users[group].add(user)

    return {
        "coverage": coverage,
        "scenarios": {
            "all": summary(accounts, users),
            "filtered": summary(retained, users),
            "filtered_without_unclassified": summary(
                retained - grouped_users[UNCLASSIFIED_GROUP], users
            ),
        },
        "groups": {
            group: summary(group_accounts, users)
            for group, group_accounts in sorted(grouped_users.items())
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "data_dir", type=Path, nargs="?", default=Path(__file__).resolve().parents[2] / "data"
    )
    args = parser.parse_args()
    print(json.dumps(report(args.data_dir), ensure_ascii=False, indent=2))
