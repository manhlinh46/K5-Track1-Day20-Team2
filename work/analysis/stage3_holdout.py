"""Prepare and score a fresh, separately labeled set for the Chặng 3 comparison."""

import argparse
import csv
import random
from pathlib import Path

from stage3_labeling import A, build_inputs, choose_a, context, load_encoder, prototypes, scores_for
from stage4_segments import PROFILES


LOCAL = Path(__file__).resolve().parents[2] / ".preclass-local"
SIZE = 15
SEED = 314


def select_messages():
    chat, hand, pilot, report = build_inputs()
    old_hand = {row["ma_tin"] for row in hand}
    previously_read_users = {row["ma_hv"] for row in chat if row["ma_tin"] in old_hand}
    previously_read_users.update(PROFILES)
    excluded = {row["ma_tin"] for row in hand + pilot + report}
    pool = sorted(
        (row for row in chat if row["ma_tin"] not in excluded and row["ma_hv"] not in previously_read_users),
        key=lambda row: row["ma_tin"],
    )
    return random.Random(SEED).sample(pool, SIZE)


def write_sheet(path, header, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def prepare(model_dir):
    LOCAL.mkdir(exist_ok=True)
    reviewer_paths = [LOCAL / f"kiem-doc-lap-nguoi-{index}.csv" for index in (1, 2)]
    adjudication = LOCAL / "kiem-doc-lap-chot.csv"
    predictions = LOCAL / "kiem-doc-lap-du-doan.csv"
    for path in [*reviewer_paths, adjudication, predictions]:
        if path.exists():
            raise ValueError(f"Phiếu đã tồn tại: {path.name}")

    messages = select_messages()
    encode = load_encoder(model_dir)
    examples = prototypes(A)
    direct = encode([f"Tin người học: {row['cau_hoc_vien_viet']}" for row in messages])
    related = encode([context(row) for row in messages])
    vectors = encode([value for _, value in examples])
    v1 = scores_for(direct, related, examples, vectors, 0.15)
    v2 = scores_for(direct, related, examples, vectors, 0.35)
    write_sheet(
        predictions, ("ma_tin", "v1", "v2"),
        ((row["ma_tin"], choose_a(row, a, False), choose_a(row, b, True))
         for row, a, b in zip(messages, v1, v2)),
    )
    for path in reviewer_paths:
        write_sheet(
            path, ("ma_tin", "tin_nguoi_hoc", "loi_ai_truoc", "tin_truoc", "nhan_A"),
            ((row["ma_tin"], row["cau_hoc_vien_viet"],
              row["loi_ai_dang_duoc_tra_loi"] or row["prior_ai"], row["prior"], "") for row in messages),
        )
    write_sheet(adjudication, ("ma_tin", "nhan_chot", "ghi_chu"), ((row["ma_tin"], "", "") for row in messages))
    print(f"Đã tạo {SIZE} tin kiểm riêng trong {LOCAL}")


def read_sheet(name, codes):
    with (LOCAL / name).open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if len(rows) != len(codes) or {row["ma_tin"] for row in rows} != codes:
        raise ValueError(f"Mã tin trong {name} không khớp mẫu đã chọn.")
    return {row["ma_tin"]: row for row in rows}


def score():
    codes = {row["ma_tin"] for row in select_messages()}
    first, second = (
        read_sheet(f"kiem-doc-lap-nguoi-{index}.csv", codes) for index in (1, 2)
    )
    adjudicated = read_sheet("kiem-doc-lap-chot.csv", codes)
    predictions = read_sheet("kiem-doc-lap-du-doan.csv", codes)
    reference = {}
    agreed = 0
    for code in sorted(codes):
        left, right = first[code]["nhan_A"].strip(), second[code]["nhan_A"].strip()
        if left not in A or right not in A:
            raise ValueError(f"Cần nhãn A từ cả hai người cho {code}.")
        if left == right:
            reference[code] = left
            agreed += 1
        else:
            final = adjudicated[code]["nhan_chot"].strip()
            if final not in A or not adjudicated[code]["ghi_chu"].strip():
                raise ValueError(f"Cần nhãn chốt và lý do cho {code}.")
            reference[code] = final
    print(f"Hai người khớp {agreed}/{SIZE}.")
    for version in ("v1", "v2"):
        matches = sum(predictions[code][version] == label for code, label in reference.items())
        print(f"{version.upper()} khớp nhãn chốt {matches}/{SIZE} ({matches / SIZE:.1%}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, help="Chuẩn bị phiếu và khóa dự đoán từ model cục bộ.")
    args = parser.parse_args()
    if args.model_dir:
        prepare(args.model_dir)
    else:
        score()
