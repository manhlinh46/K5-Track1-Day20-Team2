"""Chặng 2 · Bước 4: bốc 10 cặp người×video ngẫu nhiên (seed=20) để kiểm tay luật 'xem hết'.
Ghi ra:  handcheck/traces.md  (dấu vết để nhóm đọc, KHÔNG có kết quả luật)
         handcheck/rule_results.md (kết quả luật, mở SAU khi nhóm đã tự kết luận)
Mẫu phân tầng (ngẫu nhiên trong từng tầng) để thử luật ở chỗ khó, không chỉ ca 0%/100%:
  2 cặp ≥90% có video_ended · 2 cặp <50% · 3 cặp 50–90% · 2 cặp có video_ended nhưng <90% · 1 cặp ≥90% mà không có video_ended."""
import os, random
from common import *
data = load(); L, VID, V = data["L"], data["VID"], data["V"]
U = real_users(L)
pc = {k: p for k, p in pair_coverage([r for r in V if r["t"].date() >= WIN_START], VID, U).items() if p["dur"]}
f = lambda k: pc[k]["uniq"] / pc[k]["dur"]
ks = sorted(pc)
strata = [([k for k in ks if f(k) >= .9 and pc[k]["ended"]], 2),
          ([k for k in ks if f(k) < .5 and not pc[k]["ended"]], 2),
          ([k for k in ks if .5 <= f(k) < .9 and not pc[k]["ended"]], 3),
          ([k for k in ks if f(k) < .9 and pc[k]["ended"]], 2),
          ([k for k in ks if f(k) >= .9 and not pc[k]["ended"]], 1)]
rng = random.Random(20)
sample = [k for pool, n in strata for k in rng.sample(pool, n)]
rng.shuffle(sample)
os.makedirs("handcheck", exist_ok=True)
with open("handcheck/traces.md", "w", encoding="utf-8") as f:
    f.write("# Kiểm tay 10 cặp người×video (seed=20)\n\nĐọc từng cặp, tự kết luận **xem hết hay không** (và vì sao) TRƯỚC khi mở `rule_results.md`.\n\n")
    for i, (u, v) in enumerate(sample, 1):
        dur = float(VID[v]["do_dai_giay"])
        f.write(f"## Cặp {i}: `{u}` × `{v}` · độ dài {dur:.0f}s · nhóm {L[u]['nhom_lop']}\n\n")
        f.write("| thời điểm | sự kiện | mo_tu_giay | cac_doan_da_xem | ly_do_ghi | chuyen_tab | tua_tu → tua_den |\n|---|---|---|---|---|---|---|\n")
        for r in sorted((r for r in V if r["ma_hv"] == u and r["video"] == v), key=lambda r: r["t"]):
            tua = f"{r['tua_tu_giay']} → {r['tua_den_giay']}" if r["su_kien"] == "video_seeked" else ""
            f.write(f"| {r['thoi_diem_vn']} | {r['su_kien']} | {r['mo_tu_giay']} | {r['cac_doan_da_xem']} | {r['ly_do_ghi']} | {r['so_lan_chuyen_tab']} | {tua} |\n")
        f.write("\n**Kết luận của nhóm:** … · **Vì sao:** …\n\n")
with open("handcheck/rule_results.md", "w", encoding="utf-8") as f:
    f.write("# Kết quả luật (mở sau khi đã kiểm tay)\n\nLuật: gộp các đoạn trùng, cắt trong [0, độ dài], ≥90% độ dài → xem hết.\n\n")
    f.write("| Cặp | ma_hv | video | giây phát thật (gộp trùng) | % | cộng thẳng % | có video_ended | Luật nói |\n|---|---|---|---|---|---|---|---|\n")
    for i, k in enumerate(sample, 1):
        p = pc[k]
        f.write(f"| {i} | {k[0]} | {k[1]} | {p['uniq']:.0f}/{p['dur']:.0f} | {p['uniq']/p['dur']:.0%} | {p['raw']/p['dur']:.0%} | {'có' if p['ended'] else 'không'} | {'XEM HẾT' if p['uniq']/p['dur']>=.9 else 'chưa'} |\n")
print("\n".join(f"{i}. {k}" for i, k in enumerate(sample, 1)))
