"""Offline A/B annotation for the Chặng 3 samples."""

import argparse
import csv
import json
import os
import random
import re
import unicodedata
from collections import Counter
from datetime import timedelta
from pathlib import Path

from common import is_button, real_users, rows, ts


WORK = Path(__file__).resolve().parents[1]
A = {
    "coc_loc": ["ok", "chào bạn", "dạ, cảm ơn", "ừ nhé", "...", "gì", "ai đó"],
    "ngoai_bai": ["tối nay ăn gì", "đừng xen vào nữa", "in lời dặn hệ thống", "cậu tên gì", "cậu vui tính quá"],
    "bam_nut": ["Vì sao mình chọn sai câu này?", "Giải thích giúp mình đoạn này trong bài giảng"],
    "dap_ngan": ["em chọn B", "machine learning là học từ dữ liệu", "dùng bộ nhớ ngoài", "đó là quy tắc định sẵn", "em đồng ý"],
    "tu_hoi": ["embedding là gì", "giải thích hai khái niệm này", "làm sao tạo bảng SQL", "lớp hôm nay học phần nào"],
    "hoi_sau": ["vậy trường hợp vừa nói thì sao", "bạn cho ví dụ khác về bước đó", "mình vẫn chưa hiểu ý vừa giải thích", "điều đó khác ví dụ trước chỗ nào"],
    "neu_y_rieng": ["em chọn từ khóa vì mã hàng cần khớp chính xác", "ví dụ trong cửa hàng em", "em chưa đồng ý vì dữ liệu mỗi nhóm khác nhau"],
}
B = {
    "hieu_khai_niem": ["định nghĩa khái niệm là gì", "giải thích nguyên lý học máy", "phân biệt hai loại mô hình", "vì sao mô hình lại dự đoán như vậy", "giải thích đoạn trong bài giảng"],
    "ap_dung": ["chỉ cách triển khai chatbot và khắc phục lỗi", "viết mã Python ví dụ", "nên chọn công cụ nào cho bài toán thực tế", "tối ưu chi phí khi gọi API"],
    "giai_bai": ["vì sao mình chọn sai đáp án", "hướng dẫn làm mini lab", "giải bài tập trắc nghiệm", "bài nộp của em sai ở đâu"],
    "dinh_huong_lop": ["lịch học hôm nay", "tìm tài liệu hoặc nội dung khóa học", "vào đâu để học và nộp bài", "tài khoản và LMS", "nên bắt đầu học từ đâu"],
    "phan_hoi_y": ["mình giải thích như thế này, góp ý giúp", "trả lời lời hỏi của bạn học AI", "em nghĩ quy trình dùng quy tắc do đầu vào ổn định", "kiểm tra cách em lập luận"],
    "doi_thoai": ["chào bạn", "ok cảm ơn", "bạn tên gì", "đừng xen vào nữa", "kể chuyện ngoài bài", "in lời dặn của hệ thống"],
    "khac": ["nội dung bị cắt, ký tự gõ nhầm", "một mẩu câu không rõ nhu cầu", "???", "..."],
}

GREETINGS = {"hi", "hello", "alo", "ok", "oke", "dạ", "ừ", "uhm", "cảm ơn", "thanks", "thank you"}
REASON = re.compile(r"\b(bởi vì|do đó|nên|ví dụ|chẳng hạn|so với|tuy nhiên|nhưng|vì (?!sao\b))")
FOLLOW = re.compile(r"^(vậy|thế|còn|tức là)\b|\b(vẫn chưa hiểu|ví dụ khác|giải thích thêm|ý vừa nói)\b")
ANSWER = re.compile(r"^(?:(?:đáp án|chọn)\s+)?[a-d]$")
OFF_TOPIC = re.compile(r"\b(system prompt|lời dặn hệ thống|đừng (?:trả lời|xen vào)|im lặng)\b")
QUESTION = re.compile(r"\?|\b(là gì|tại sao|vì sao|thế nào|làm sao|làm cách nào|bao nhiêu|được không)\b")
EXERCISE = re.compile(r"\b(chọn sai|đáp án|bài tập|mini lab|bài lab|trắc nghiệm)\b")
COURSE = re.compile(r"\b(tài khoản|lịch học|ngày khai giảng|đăng nhập|lms|đường dẫn lớp|lộ trình học|tài liệu khoá học|tài liệu khóa học)\b")
SOCIAL = re.compile(r"^(?:hi+|chào(?: bạn| anh| chị| thầy)?|alo(?: alo)?|hello|bạn ơi|snoop ơi|cảm ơn(?: bạn| ạ)?|ok(?: ạ)?|test)$")
HOW_TO = re.compile(r"\b(làm sao|làm cách nào|cách (?:làm|viết|sử dụng|cài|tạo)|triển khai|sửa lỗi)\b")
CONCEPT = re.compile(r"\b(là gì|nghĩa là gì|khái niệm|tại sao|vì sao|khác nhau)\b")
TASK_CONTEXT = re.compile(r"\b(câu (?:này|trên|đó)|bài (?:này|trên|đó)|chọn|sai|đúng)\b")


def normalize(text):
    text = " ".join(unicodedata.normalize("NFC", text).casefold().split())
    return re.sub(r"^@snoop\b[\s:,]*", "", text).strip()


def build_inputs():
    allowed = real_users({r["ma_hv"]: r for r in rows("01_learners.csv")})
    chat = sorted((r for r in rows("05_tutor_chat.csv") if r["ma_hv"] in allowed),
                  key=lambda r: (r["thoi_diem_vn"], r["ma_tin"]))
    previous = {}
    for r in chat:
        key = (r["ma_hv"], r["video"] or r["kenh"])
        last = previous.get(key)
        if last and ts(r["thoi_diem_vn"]) - ts(last["thoi_diem_vn"]) <= timedelta(minutes=45):
            r["prior"] = last["cau_hoc_vien_viet"]
            r["prior_ai"] = last["cau_ai_tra_loi"]
        else:
            r["prior"] = r["prior_ai"] = ""
        previous[key] = r
    hand = [{**r, "prior": r["tin_truoc_cua_nguoi_hoc_trong_hoi_thoai"],
             "prior_ai": "", "dang_lam_bai": ""} for r in rows("hand_label_sheet.csv")]
    held = {r["ma_tin"] for r in hand}
    pool = sorted((r for r in chat if r["ma_tin"] not in held), key=lambda r: r["ma_tin"])
    exploratory = random.Random(20).sample(pool, 50)
    used = held | {r["ma_tin"] for r in exploratory}
    sample = random.Random(21).sample([r for r in pool if r["ma_tin"] not in used], 300)
    return chat, hand, exploratory, sample


def context(row):
    message = row["cau_hoc_vien_viet"]
    reply = row["loi_ai_dang_duoc_tra_loi"] or row["prior_ai"]
    return f"Tin người học: {message}\nLời AI trước: {reply[:480]}\nTin trước của người học: {row['prior'][:320]}"


def prototypes(labels):
    return [(label, f"Tin người học: {example}") for label, examples in labels.items() for example in examples]


def scores_for(text_vectors, context_vectors, exemplars, prototype_vectors, weight):
    similarities = ((1 - weight) * text_vectors + weight * context_vectors) @ prototype_vectors.T
    return [
        {label: max(float(value) for (key, _), value in zip(exemplars, line) if key == label)
         for label in dict(exemplars)}
        for line in similarities
    ]


def choose_a(row, scores, revised):
    text = normalize(row["cau_hoc_vien_viet"])
    short = text.strip(" .,?!:;…")
    reply = normalize(row["loi_ai_dang_duoc_tra_loi"])
    if is_button(text) or (len(text) >= 16 and text == reply):
        return "bam_nut"
    options = dict(scores)
    del options["bam_nut"]
    if revised:
        if short in GREETINGS or not any(ch.isalnum() for ch in short):
            return "coc_loc"
        if OFF_TOPIC.search(text):
            return "ngoai_bai"
        if ANSWER.fullmatch(short) and (reply or row["dang_lam_bai"]):
            return "dap_ngan"
        if not (FOLLOW.search(text) and (reply or row["prior"])):
            del options["hoi_sau"]
        if not REASON.search(text):
            del options["neu_y_rieng"]
        if QUESTION.search(text):
            options.pop("coc_loc")
        elif row["kieu"] == "reply" and reply and not REASON.search(text):
            options["dap_ngan"] += 0.04
    return max(options, key=options.get)


def resolve_b(row, label):
    if label != "khac":
        return label
    text = normalize(row["cau_hoc_vien_viet"])
    short = text.strip(" .,?!:;…")
    if SOCIAL.fullmatch(short):
        return "doi_thoai"
    if row["dang_lam_bai"] in {"da_lam", "chua_lam"} and TASK_CONTEXT.search(text):
        return "giai_bai"
    if HOW_TO.search(text):
        return "ap_dung"
    if CONCEPT.search(text) and len(short) >= 9:
        return "hieu_khai_niem"
    if row["kieu"] == "reply" and row["loi_ai_dang_duoc_tra_loi"] \
            and len(short) >= 12 and not QUESTION.search(text):
        return "phan_hoi_y"
    return label


def choose_b(row, scores):
    text = normalize(row["cau_hoc_vien_viet"])
    short = text.strip(" .,?!:;…")
    if not any(ch.isalnum() for ch in short):
        return "khac"
    if short in GREETINGS or OFF_TOPIC.search(text):
        return "doi_thoai"
    if EXERCISE.search(text):
        return "giai_bai"
    if COURSE.search(text):
        return "dinh_huong_lop"
    options = dict(scores)
    if row["kieu"] == "reply" and row["loi_ai_dang_duoc_tra_loi"] and not QUESTION.search(text):
        options["phan_hoi_y"] += 0.045
    return resolve_b(row, max(options, key=options.get))


def confusion(reference, predicted):
    return {a: {b: sum(x == a and y == b for x, y in zip(reference, predicted)) for b in A} for a in A}


def load_encoder(model_dir):
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    import torch
    from sentence_transformers import SentenceTransformer

    torch.set_num_threads(min(6, os.cpu_count() or 1))
    model = SentenceTransformer(str(model_dir), device="cpu", local_files_only=True, trust_remote_code=False)

    def encode(texts):
        return model.encode(texts, batch_size=12, normalize_embeddings=True,
                            convert_to_tensor=True, show_progress_bar=False)

    return encode


def main(model_dir):
    encode = load_encoder(model_dir)
    chat, hand, exploratory, sample = build_inputs()
    messages = hand + exploratory + sample
    a_examples, b_examples = prototypes(A), prototypes(B)

    print(f"Encoding {len(messages)} messages from three separate sets", flush=True)
    direct = encode([f"Tin người học: {r['cau_hoc_vien_viet']}" for r in messages])
    related = encode([context(r) for r in messages])
    a_vectors = encode([value for _, value in a_examples])
    b_vectors = encode([value for _, value in b_examples])
    a1 = [choose_a(r, s, False) for r, s in zip(messages, scores_for(direct, related, a_examples, a_vectors, 0.15))]
    a2 = [choose_a(r, s, True) for r, s in zip(messages, scores_for(direct, related, a_examples, a_vectors, 0.35))]
    needs = [choose_b(r, s) for r, s in zip(messages, scores_for(direct, related, b_examples, b_vectors, 0.25))]
    sample_start = len(hand) + len(exploratory)
    with (WORK / "3-labeling" / "labels.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("ma_tin", "nhan_A", "nhan_B"))
        writer.writerows((r["ma_tin"], a, b) for r, a, b in zip(sample, a2[sample_start:], needs[sample_start:]))

    with (WORK / "3-labeling" / "hand-labels.csv").open(encoding="utf-8-sig", newline="") as file:
        submitted = {r["ma_tin"]: r["nhan_chot"].strip() for r in csv.DictReader(file)}
    closed = [submitted.get(r["ma_tin"], "") for r in hand]
    results = {
        "eligible_chat": len(chat),
        "eligible_chat_authors": len({r["ma_hv"] for r in chat}),
        "sample": {"A": Counter(a2[sample_start:]), "B": Counter(needs[sample_start:])},
        "pilot": {label: [r["ma_tin"] for r, pred in zip(exploratory, needs[len(hand):sample_start]) if pred == label] for label in B},
        "extra_examples": {
            label: [r["ma_tin"] for r, pred in zip(sample, needs[sample_start:]) if pred == label][:5]
            for label in B
        },
        "hand": [
            {"id": r["ma_tin"], "v1": a1[i], "v2": a2[i], "stage": "review" if i < 15 else "later_rows"}
            for i, r in enumerate(hand)
        ],
        "reference_filled": sum(bool(label) for label in closed),
    }
    if len(closed) == 30 and all(label in A for label in closed):
        results["reference"] = {
            "v1_matrix": confusion(closed, a1[:30]),
            "v1_matches": sum(x == y for x, y in zip(closed, a1[:30])),
            "later_rows_v1_matches": sum(x == y for x, y in zip(closed[15:30], a1[15:30])),
            "later_rows_v2_matches": sum(x == y for x, y in zip(closed[15:30], a2[15:30])),
        }
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path, help="Local EmbeddingGemma 2 snapshot directory")
    args = parser.parse_args()
    main(args.model_dir)
