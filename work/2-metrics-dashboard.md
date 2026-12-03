# Chặng 2 · Đo và dựng dashboard

> Mọi số trong file này tính bằng các script trong [`analysis/`](analysis/). Luật chung (lọc tài khoản, khoảng thời gian, gộp đoạn trùng, nhận diện tin bấm nút) nằm ở một chỗ: [`analysis/common.py`](analysis/common.py). Chạy lại: `python stage2_metrics.py`, `python stage2_partB.py`, `python stage2_dashboard.py` trong thư mục `work/analysis/`.
>
> **Phạm vi mặc định** (trừ khi ghi khác): bỏ nhóm `dev` và `labcoach-k3` (N1); khoảng **07/10–30/11/2026**, là khoảng mọi file lõi đều có ghi (N2); "người hoạt động" là người có ít nhất một dấu vết ở bất kỳ file nào trong khoảng đó: **595 người**.

## Bộ metric (Bước 1)

| # | Metric | Định nghĩa | Tính từ file và cột nào | Output hay outcome | Vì sao chọn |
|---|---|---|---|---|---|
| 1 | **North Star · Bài học xong / người / tuần** | Một "bài học xong" là một cặp người × ngày học mà người đó **xem hết** (luật N3) ít nhất 50% số video có độ dài của ngày học đó. Chia cho số người có hành vi học trong tuần (theo tuần lịch, bắt đầu từ thứ Hai) | `04`: `video_segments_flushed.cac_doan_da_xem`, `video`, `video_opened.thoi_diem_vn`; `03`: `ngay_hoc`, `do_dai_giay` | Outcome (gần) | Bám thẳng vào core action ở Chặng 1: "học xong bài của ngày học N". Đây là đơn vị theo nhịp khoá học. Bài xong thì gần với "đến lớp đã nắm bài" hơn là số lượt mở |
| 2 | **Activation trong 7 ngày** | Xem hết ít nhất 1 video trong 7 ngày kể từ **lần học đầu tiên**. Mẫu số: người hoạt động có lần học đầu tiên trước 24/11 (để đủ 7 ngày theo dõi) | `04` (như trên); mốc bắt đầu = dấu vết học sớm nhất ở `04`/`05`/`07`/`08` | Outcome (gần) | Lần đầu người học thật sự nhận nội dung, chứ không chỉ mở app. Không lấy ngày tạo tài khoản làm mốc vì tài khoản được tạo hàng loạt (xem phần Activation bên dưới) |
| 3 | **Retention tuần 1** (đủ 6 thành phần, xem bên dưới) | % người có hành vi học ở tuần lịch ngay sau tuần học đầu tiên | `04`, `05`, `07`, `08`: `ma_hv`, `thoi_diem_vn` | Outcome | Nhịp ở Chặng 1 là theo tuần khoá học, không theo ngày |
| 4 | **Engagement · độ rộng** | % người hoạt động dùng **có giá trị** từ 2 tính năng trở lên: xem hết ≥1 video, gửi ≥1 tin tự viết cho AI, viết ≥1 ý trong sổ | `04`; `05.cau_hoc_vien_viet` (bỏ câu do nút sinh ra); `07.ma_hv` | Output | Chọn **độ rộng** thay cho số tin hay số phút, vì hai góc kia dễ bị thổi phồng (tin bấm nút, video chạy ở tab khác). Kết quả: **20,0%** (119/595); 326 người (55%) không dùng tính năng nào có giá trị. Tần suất được báo kèm: 56% tuần có học chỉ học 1 ngày (615/1.090 cặp người × tuần) |
| 5 | **Video · Tỷ lệ xem hết** | Cặp người × video có phần thật sự phát (gộp đoạn trùng, cắt trong [0, độ dài]) ≥90% độ dài / cặp người × video đã mở | `04`: `cac_doan_da_xem`, `video_opened`; `03.do_dai_giay` | Outcome (gần) | Metric của tính năng video. Luật chọn ở N3 |
| 6 | **Trợ giảng AI · % dùng (tự viết)** | Người gửi ≥1 tin **tự viết** (không tính câu "giải thích giúp mình đoạn này…" và "Vì sao mình chọn sai câu này?") / người hoạt động | `05`: `ma_hv`, `cau_hoc_vien_viet`, `thoi_diem_vn` | Output | Metric của tính năng AI. Đây là output, nên đọc kèm H1 và nhãn A ở Chặng 3 (mức chủ động) |
| 7 | **Sổ hiểu bài · % viết** | Người viết ≥1 ý / người hoạt động từ 17/11 | `07.ma_hv`; mẫu số từ mọi file, chỉ tính từ 17/11 | Outcome (gần) | Viết lại ý bằng lời mình là hành vi gần với "hiểu bài" nhất mà log ghi được. Luật chọn ở N4 |
| 8 | **Canh chừng · Bài xong có tự xử lý ý** | % bài học xong (metric 1) mà trong **cùng ngày học** người đó có ≥1 tin tự viết cho AI hoặc ≥1 ý trong sổ | `04` + `05` (`ngay_hoc`, tin tự viết) + `07` (`ngay_hoc`) | Outcome (canh chừng) | Nếu đội sản phẩm đẩy North Star bằng cách cắt ngắn video hay tự chuyển video, "bài xong" sẽ tăng mà người học có thể chỉ để video chạy. Chỉ số này sẽ tụt nếu học trở nên thụ động. Kèm thêm: độ trễ AI p90 = 4,7 giây (không để tăng khi đẩy dùng AI) |

**Activation:** sự kiện bắt đầu = **dấu vết học đầu tiên** (mở video, gửi tin, thao tác sổ) trong khoảng 07/10–30/11 · sự kiện activation = **xem hết (≥90% phát thật) ít nhất 1 video** · khung thời gian = **7 ngày**. Kết quả: **175/532 = 32,9%**. Nếu lấy ngày tạo tài khoản làm mốc thì chỉ còn 113/532 = 21,2%. Mốc đó sai vì 721 tài khoản AI20K Level 3-4 được tạo cùng ngày 05/11, trong khi nhiều người tới 09/11 mới học. Nhiều tài khoản K4 tạo ngày 10/09 mà tháng 10 mới học, nên với họ 7 ngày đã trôi qua trước khi họ bắt đầu.

**Retention (6 thành phần):**
1. **Ai:** người hoạt động sau khi lọc N1 (bỏ `dev`, `labcoach-k3`), trong khoảng 07/10–30/11.
2. **Mốc bắt đầu:** tuần lịch (thứ Hai–Chủ nhật) chứa **dấu vết học đầu tiên** của người đó.
3. **Hành vi tính là quay lại:** có ít nhất một **hành vi học**: mở video (`04`), gửi tin (`05`), thao tác sổ (`07`/`08`). **Không tính** chỉ mở app (`02`) hay chỉ có bạn học AI tự lên tiếng (`06`).
4. **Nhịp:** theo **tuần**, theo kết luận nhịp ở Chặng 1: khoá học đi theo ngày học, mỗi người vào 1–2 ngày mỗi tuần.
5. **Kỳ đo:** tuần 1 (tuần ngay sau tuần bắt đầu); báo thêm tuần 2.
6. **Mẫu số:** người có tuần bắt đầu đủ sớm để có trọn kỳ đo. Tuần đầy đủ cuối cùng là tuần 23–29/11, nên với tuần 1 chỉ tính người bắt đầu từ tuần 16/11 trở về trước.

Kết quả: **tuần 1 = 217/529 = 41,0%** · tuần 2 = 167/503 = 33,2% · riêng lớp AI20K Level 3-4: tuần 1 = 48,1%, tuần 2 = 39,9%.

**North Star:** bài học xong / người / tuần · **Chỉ báo sớm:** activation trong 7 ngày (người chưa từng xem hết video nào thì chưa thể có bài học xong) · **Chỉ số canh chừng:** % bài xong có tự xử lý ý (31,5%), kèm độ trễ AI p90.

## Ba giả thuyết
1. **H1:** Người học **tự viết** ít nhất 1 tin cho trợ giảng AI thì **xem hết nhiều video hơn và quay lại tuần sau nhiều hơn**, vì AI gỡ chỗ vướng nên họ học tiếp được.
2. **H2:** Video **càng dài** thì tỷ lệ xem hết **càng thấp**, vì người học vào app theo từng khoảng ngắn (sáng trước giờ học, tối muộn).
3. **H3:** Người **viết ít nhất 1 ý** trong Sổ hiểu bài thì **học lại vào những ngày sau nhiều hơn** người chỉ mở sổ, vì tự viết lại giúp nhớ và tạo thói quen ôn.

## Lọc tài khoản (Bước 2)

**Lọc gì, dựa vào đâu:**

| Nhóm (`01.nhom_lop`) | Tài khoản | Có dấu vết | Quyết định | Bằng chứng |
|---|---:|---:|---|---|
| `dev` | 5 | 3 | **Bỏ** | Tên nhóm là nhóm phát triển, không phải lớp. Hành vi khác hẳn người học: trung bình 426 dòng video mỗi người, gấp khoảng 5 lần lớp chính (89,6). `HV3A97C8` hoạt động 33 ngày, trải đủ 15 ngày học, không theo lịch lớp nào. `HV11B9E8` là người nhắn nhiều nhất cả data (81 tin), có tin kiểu dò hệ thống |
| `labcoach-k3` | 21 | 0 | **Bỏ** | Tài khoản của coach (nội bộ). Không có dấu vết nào nên không làm đổi tử số, nhưng làm phình mẫu số "tổng tài khoản" |
| `(không ghi)` | 53 | 9 | **Giữ** (báo kèm số khi bỏ) | Không ghi khoá, ngày tạo lẻ tẻ (13/10, 17/11, 26/11, 29/11), nên có thể là học viên vào muộn. Hành vi bình thường: 1–2 ngày, 1–3 ngày học, có 2 người viết sổ. Không có bằng chứng hành vi nào cho thấy là test |
| Các lớp còn lại | 2.036 | 677 | Giữ | `AI20K Level 3-4`, `AI20K Level 2`, `3A`, `3B`, `2A`, `2B` |

**Tài khoản có sẵn nhưng chưa từng dùng:** 1.429/2.115 tài khoản (**67,6%**) không có dấu vết nào ở bất kỳ file nào. Có những lớp gần như không hoạt động: `2A` 0/148, `2B` 1/148, `AI20K Level 2` 17/362 (5%). Vì vậy mọi tỷ lệ trên dashboard đều chia cho **người hoạt động**, không chia cho tổng tài khoản. Chia cho tổng tài khoản thì chỉ đo được việc nhập danh sách lớp, không đo được sản phẩm.

**Số chính đổi bao nhiêu:**

| | Tài khoản | Người hoạt động | Xem hết (cặp) | Dùng AI (tự viết) | Người nhắn nhiều nhất |
|---|---:|---:|---:|---:|---|
| Không lọc | 2.115 | 598 | 40,6% (2.040/5.029) | 30,1% (180/598) | 81 tin, nhóm **dev** |
| **Bỏ dev + labcoach-k3 (chọn)** | 2.089 | 595 | 41,1% (2.033/4.950) | 29,9% (178/595) | 72 tin, AI20K |
| Bỏ thêm (không ghi) | 2.036 | 588 | 41,2% (2.032/4.930) | 29,8% (175/588) | 72 tin, AI20K |

Các tỷ lệ chính chỉ đổi dưới 1 điểm phần trăm vì tài khoản test ít. Nhưng **bảng xếp hạng thì đổi**: không lọc thì "người dùng AI nhiều nhất" là tài khoản dev. Ở Chặng 4, khi chọn pro user, điều này quan trọng hơn nhiều so với các tỷ lệ.

**Hai nguồn, hai mốc thời gian:** 05 ghi từ 16/09, 02 từ 25/09, 04 từ 06/10, 06 từ 07/10, 08 từ 17/11. Mọi tỷ lệ lấy tử số và mẫu số trong **cùng khoảng 07/10–30/11**. Riêng Sổ hiểu bài thì cả tử số lẫn mẫu số đều tính **từ 17/11**.

## Năm ngã rẽ (Bước 3)

| # | Ngã rẽ | Phương án chọn | Số | Phương án bỏ | Số | Vì sao chọn |
|---|---|---|---|---|---|---|
| N1 | Lọc tài khoản | Bỏ `dev`, `labcoach-k3`; giữ `(không ghi)` | 2.089 tài khoản · 595 hoạt động · xem hết 41,1% · dùng AI 29,9% | (a) Không lọc · (b) bỏ thêm `(không ghi)` | (a) 598 hoạt động · 40,6% · 30,1% · (b) 588 · 41,2% · 29,8% | Lọc theo **bằng chứng** (tên nhóm + hành vi bất thường), không lọc theo nghi ngờ. `(không ghi)` có hành vi như học viên thật, nên bỏ đi là mất người thật |
| N2 | Ai là người hoạt động, trong khoảng thời gian nào | Có dấu vết ở **bất kỳ file nào** (kể cả chỉ có chat), trong **07/10–30/11** | **595** người (28,5% tài khoản) → dùng AI tự viết **29,9%** | (a) Bất kỳ file nào, **toàn bộ 10/09–30/11** · (b) chỉ tính người có `session_started` ở 02 | (a) 683 người → dùng AI **39,1%** · (b) 579 người | (a) làm phình tỷ lệ dùng AI: chat (05) ghi từ 16/09, còn video (04) từ 06/10, nên người chỉ hoạt động trước 07/10 (88 người) chỉ có thể xuất hiện qua chat. (b) bỏ sót người học thật: 75 người có chat mà không có dòng nào ở 02. Ghi thêm: chia cho tổng tài khoản thì chỉ còn 8,5% |
| N3 | Thế nào là xem hết (và một lượt xem là gì) | Đơn vị = **cặp người × video**; luật = phần **thật sự phát**, **gộp đoạn trùng**, ≥**90%** độ dài | **41,1%** (2.033/4.950 cặp). Ngưỡng 80%: 42,3% · 95%: 39,5% | (a) Có sự kiện `video_ended` · (b) cộng thẳng các đoạn (tính trùng) ≥90% · (c) đơn vị = **mỗi lượt mở** | (a) 40,0% · (b) 42,2% · (c) **22,2%** (2.147/9.673 lượt) | (a) `video_ended` sinh ra được mà không xem hết: **100 cặp** có ended nhưng phát dưới 90% (tua tới cuối, xem cặp 8 ở phần kiểm tay: ended mà chỉ phát 19%). Ngược lại, 152 cặp phát ≥90% mà không có ended. (b) Tính trùng làm 949 cặp vượt 100%. (c) Mở lại để xem tiếp chỗ cũ bị tính thành nhiều "lượt dở", trong khi người học vẫn xem hết video. Ngưỡng 90% thay vì 100% để chừa chỗ cho vài giây cuối mà trình phát có thể không ghi, và cho người bỏ qua phần kết. Đổi ngưỡng từ 80% sang 95% chỉ làm số đổi 2,8 điểm, nên kết luận không phụ thuộc vào ngưỡng. 31 cặp thuộc 6 video không có độ dài bị loại |
| N4 | Ai dùng Sổ hiểu bài, mẫu số | Tử số = **viết ≥1 ý** (07); mẫu số = **người hoạt động từ 17/11** | **8,5%** (27/317) | Tử số = **mở sổ**; mẫu số = tổng tài khoản / người hoạt động cả kỳ | Mở sổ / hoạt động từ 17/11: **36,3%** (115/317) · viết / tổng tài khoản: **1,3%** · viết / hoạt động cả kỳ: 4,5% | Mở tab chưa phải dùng, vì giá trị nằm ở bản viết (Core Action Card). Mẫu số phải là người **có cơ hội thấy** sổ (hoạt động từ ngày ra mắt). Chia cho cả kỳ là phạt một tính năng mới 13 ngày tuổi |
| N5 | Thế nào là quay lại | Đếm **số ngày khác nhau có hành vi học** | ≥2 ngày học: **65,7%** (391/595) · retention tuần 1: **41,0%** | Đếm **số phiên** (`session_started`, 02) | ≥2 phiên: **55,5%** (330/595) · retention tuần 1: **26,8%** | Phiên không phản ánh việc học: **236 người** có số ngày học nhiều hơn số phiên, tức là để tab mở nhiều ngày hoặc phiên không được ghi. 16 người có học mà **không có phiên nào**. Ngược lại, 28 người có ≥2 phiên nhưng chỉ học 1 ngày (đăng nhập lại trong ngày). Tính theo ngày còn khớp với nhịp đo theo tuần khoá học |

## Kiểm tay 10 cặp người × video (Bước 4)

**Cách chọn:** bốc ngẫu nhiên **trong từng tầng**, hạt giống `20` (script [`analysis/stage2_handcheck.py`](analysis/stage2_handcheck.py)): 2 cặp ≥90% có `video_ended` · 2 cặp <50% · 3 cặp 50–90% · 2 cặp có `video_ended` nhưng <90% · 1 cặp ≥90% mà không có `video_ended`. Lần bốc đầu (ngẫu nhiên đơn thuần) toàn ra ca 0% hoặc 100%, không thử được luật ở chỗ khó, nên chúng tôi đổi sang bốc theo tầng.

Dấu vết để đọc: [`analysis/handcheck/traces.md`](analysis/handcheck/traces.md) · kết quả của luật (mở **sau** khi đã tự kết luận): [`analysis/handcheck/rule_results.md`](analysis/handcheck/rule_results.md).


Khớp **10 / 10**. Không có cặp nào lệch, nhưng có bốn cặp đáng chú ý: cặp 6 và 8 (có `video_ended` mà không xem hết), cặp 7 (ca ranh giới) và cặp 9 (dấu vết bất thường).

**Cách làm:** AI (Claude Code) gộp các đoạn và tính % cho từng cặp. Nhóm đối chiếu từng con số với các dòng trong `traces.md`, rồi tự kết luận, kể cả ở các ca ranh giới (cặp 7, cặp 9).

| Cặp | Nhóm kết luận | Luật nói | Khớp? | Ghi chú |
|---|---|---|---|---|
| 1 | chưa | chưa | khớp | |
| 2 | chưa | chưa | khớp | |
| 3 | chưa | chưa | khớp | Tua lùi xem lại: gộp trùng ra 64%, cộng thẳng ra 84%. Cho thấy vì sao phải gộp đoạn trùng |
| 4 | chưa | chưa | khớp | Chỉ có `video_opened`, không phát giây nào (insight 1) |
| 5 | xem hết | xem hết | khớp | |
| 6 | chưa | chưa | khớp | Có `video_ended` nhưng chỉ phát 57%: mở ra là tua 0→131 rồi lùi về 83,3, bỏ qua 83 giây đầu. Bằng chứng không dùng `video_ended` (N3) |
| 7 | xem hết | xem hết | khớp | Ca ranh giới: phát liền `0–205.8` = 94%, không có `video_ended`, rời trang khi còn 14 giây. Nhóm chấp nhận là xem hết; nếu đòi 100% hoặc đòi có `ended` thì sẽ lệch |
| 8 | chưa | chưa | khớp | Có `video_ended` nhưng chỉ phát 19% (`204.4–251.9`): 24 lần tua liên tiếp, mỗi lần nhảy vài giây, tức là kéo thanh trượt để lướt |
| 9 | chưa | chưa | khớp | **Dấu vết bất thường:** ghi đã phát `0–285.6` chỉ 23 giây sau khi mở, ở tốc độ 1x. Trên toàn data có 569/12.146 lần gửi đoạn (4,7%) ghi số giây phát nhiều hơn 1,5 lần thời gian đồng hồ trôi qua; chúng thuộc 493 cặp, trong đó 388 cặp đang được tính là xem hết. Cần hỏi đội kỹ thuật |
| 10 | xem hết| xem hết | khớp | |

## Đối chiếu với AI (Bước 4)

**Công cụ:** _(ghi tên công cụ và model)_, chế độ không lấy dữ liệu để huấn luyện · **Đính kèm:** `01_learners.csv`, `03_videos.csv`, `04_video_events.csv`, `05_tutor_chat.csv`, `docs/data-dictionary.md` · **Cách hỏi:** xem [`analysis/ai_check_prompt.md`](analysis/ai_check_prompt.md). Vòng 1 hỏi nguyên văn hai câu trong đề, không gợi ý gì. Vòng 2 hỏi tiếp cách tính (tử số, mẫu số, luật, lọc, khoảng thời gian, tin bấm nút).

### Vòng 1 · Câu trả lời của AI (nguyên văn)

> Tôi sẽ tính trực tiếp từ các file: nối mã người học giữa file 01, 04 và 05, rồi đo "xem hết" bằng phần video đã xem so với độ dài.
>
> Tôi đã có đủ số liệu và đang đối chiếu lần cuối trước khi trả lời.
>
> Hai con số phụ thuộc nhiều vào mẫu số. Data có 2.115 tài khoản, nhưng phần lớn được tạo hàng loạt khi nhập danh sách lớp, nên chỉ 594 người thực sự mở video. Tôi lấy 594 người này làm mẫu số chính.
>
> **1. Xem hết video: khoảng 33–36% người học**
>
> - Trong 594 người đã mở video, có 214 người (36,0%) có ít nhất một video chạy tới cuối.
> - Nếu yêu cầu thêm là đã phát thật ≥90% độ dài video (loại trường hợp tua thẳng tới cuối), con số là 194 người (32,7%).
> - Nếu chia cho cả 2.115 tài khoản, tỷ lệ chỉ còn 9–10%.
> - Tính theo lượt, 39,8% lượt mở video (người × video) chạy tới cuối.
> - Mức xem hết khá thấp. Chỉ 5 người (0,8%) xem hết tất cả video họ đã mở, và 380 người (64%) không xem hết video nào.
>
> **2. Dùng trợ giảng AI: khoảng 35% người học**
>
> - Có 299 người gửi ít nhất một tin cho AI (file 05), tức 14,1% trên 2.115 tài khoản.
> - Phải so cùng khoảng thời gian. File 05 bắt đầu từ 16/09, còn file 04 từ 06/10, nên 79 người có chat nhưng không có dấu vết video chỉ vì video chưa được ghi lúc đó.
> - Trong khoảng 06/10–30/11 của cả hai file, 209 trên 594 người xem video có chat với AI, tức 35,2%.
> - Nếu gộp cả giai đoạn từ 16/09 thì là 220 trên 594, tức 37,0%.
> - Mức dùng sâu khác nhau: 81 người chỉ gửi đúng 1 tin, và 181 người gửi từ 3 tin trở lên.
>
> Còn một điểm đáng chú ý: nhóm có chat AI hoàn thành video nhiều hơn hẳn. Trong nhóm dùng AI, 64% xem hết ít nhất một video, còn ở nhóm không dùng AI là 19,5%. Đây chỉ là tương quan, vì người học tích cực thường làm cả hai việc.
>
> **Chọn cách tính khác thì số đổi**
>
> - **Tin tự động:** tôi tính cả tin do nút bấm tự sinh ra, vì đó vẫn là người học chủ động bấm.
> - **Chỉ hỏi Snoop:** nếu tính người hỏi trực tiếp (`kieu = question`) thì là 290 người, gần như không đổi.
> - **Video thiếu độ dài:** 6 video không có độ dài nên không kiểm tra được ngưỡng 90%. Ở cách tính 32,7%, tôi tính các video này là xem hết nếu có sự kiện `video_ended`.
> - **Giai đoạn đầu:** video chỉ được ghi từ 06/10, nên người chỉ học các ngày đầu có thể bị bỏ sót ở câu 1.
>
> Nếu cần nộp một con số duy nhất cho mỗi câu, bạn nên ghi kèm mẫu số: "36% trong 594 người đã mở video" và "35% trong 594 người đã mở video, giai đoạn 06/10–30/11". Đừng ghi "10%" hay "14%" trên 2.115 tài khoản, vì mẫu số đó gồm cả những người chưa từng dùng app.

### Vòng 2 · Câu trả lời của AI khi hỏi cách tính (nguyên văn)

> Câu (f) tôi chưa tách tin tự điền ra khi tính, nên tôi chạy lại để có số thật thay vì ước lượng.
>
> Tôi vừa chạy lại để có số thật cho phần tin tự điền. Phần "tử số" của các con số cũ lấy từ các lần tính trước. Tôi cũng sửa một chỗ trong câu trả lời trước ở mục (e).
>
> ## Câu 1: xem hết video
>
> **Con số 36,0%**
> - **a)** Tử số 214, mẫu số 594.
> - **b)** Dùng file 04. Tử số là số `ma_hv` có ít nhất một dòng `su_kien = video_ended`. Mẫu số là số `ma_hv` khác nhau có bất kỳ dòng nào trong file 04.
>
> **Con số 32,7%**
> - **a)** Tử số 194, mẫu số 594.
> - **b)** Dùng file 04 và file 03. Người được tính khi có ít nhất một cặp (người, video) thỏa cả hai điều kiện:
>   - có sự kiện `video_ended`;
>   - phần đã xem ≥ 90% `do_dai_giay`. Phần đã xem là hợp các đoạn trong `cac_doan_da_xem` ở các dòng `video_segments_flushed`, rồi chia cho độ dài video.
> - 6 video không có độ dài thì chỉ cần có `video_ended`.
>
> **Con số 9–10% trên toàn bộ tài khoản**
> - **a)** 214/2.115 = 10,1% và 194/2.115 = 9,2%.
> - **b)** Dùng file 01 làm mẫu số, tử số như trên.
>
> **Con số 39,8% theo cặp (người × video)**
> - **a)** Tử số 2.001, mẫu số 5.030.
> - **b)** Mẫu số là các cặp có độ dài video, nên 33 cặp thuộc 6 video không có độ dài bị loại. Tử số là cặp có `video_ended`.
> - Nếu giữ cả 33 cặp đó thì là 2.001/5.063 = 39,5%.
>
> **Hai con số khác: 0,8% và 64%**
> - **0,8%:** 5/594, là số người xem hết mọi video họ đã mở.
> - **64%:** 380/594, là số người không có video nào có `video_ended`.
>
> **c) Lọc tài khoản.** Tôi không lọc tài khoản nào. Có 3 tài khoản nhóm `dev` trong số 594 người, và 2 trong số đó có xem hết. Loại 3 tài khoản này thì tỷ lệ là 212/591 = 35,9%, gần như không đổi.
>
> **d) Khoảng thời gian.** Tôi dùng toàn bộ file 04, từ 06/10 đến 30/11/2026. Video của ngày 1–3 và các ngày trước 06/10 có thể chưa được ghi, nên số này có thể thiếu người xem sớm.
>
> **e) Định nghĩa "lượt xem" và "xem hết"**
> - Con số chính tính theo từng người: một người được tính là xem hết nếu có ít nhất một video thỏa điều kiện.
> - Con số 39,8% tính theo cặp (người × video), gộp mọi lần mở của cặp đó.
> - Tôi không tính theo từng lần mở video.
> - **Xem lại có bị tính hai lần không?** Không. Các đoạn trùng chỉ tính một lần trong từng cặp (người × video), kể cả khi xem lại ở ngày khác. Đây chỉ là cách đo độ phủ, không phải số lượt phát.
> - **Chỗ cần sửa:** câu trả lời trước ghi dòng "2.001 trên 5.030" mà không nói rõ mẫu số đã loại 33 cặp thiếu độ dài. Vì vậy 39,8% và 39,5% đều đúng, chỉ khác mẫu số.
>
> ## Câu 2: dùng trợ giảng AI
>
> **a) và b) Tử số, mẫu số, nguồn**
> - Dùng file 05, đếm số `ma_hv` khác nhau có ít nhất một dòng, kết hợp với tập 594 người của file 04.
> - **35,2%:** tử số 209, mẫu số 594. Tử số là người có tin từ 06/10 trở đi (`thoi_diem_vn >= 2026-10-06`) và cũng nằm trong 594 người đó.
> - **37,0%:** tử số 220, mẫu số 594. Tử số là người có tin ở mọi thời điểm của file và nằm trong 594 người.
> - **14,1%:** 299/2.115, không có điều kiện nào khác.
>
> **c) Lọc tài khoản.** Không lọc.
>
> **d) Khoảng thời gian.** Con số 35,2% dùng 06/10–30/11. Con số 37,0% và 14,1% dùng toàn file 05, tức 16/09–30/11. Tôi dùng mốc 06/10 vì video chỉ được ghi từ ngày đó, nên hai tập người mới so được với nhau.
>
> **f) Tin tự điền khi bấm nút.** Trong các con số tôi đưa trước đó, các tin này đều được tính. Tôi nhận diện chúng bằng đầu câu "giải thích giúp mình đoạn này trong bài giảng" và "Vì sao mình chọn sai câu này", và phát hiện:
> - 539 trên 2.213 tin là tin tự điền, do 101 người bấm.
> - 30 người chỉ có tin tự điền, không tự gõ tin nào.
>
> ## Nếu tính cách khác thì con số đổi thành
>
> | Cách tính | Kết quả |
> |---|---|
> | **Câu 1** chỉ cần `video_ended`, trên 594 người | 214 → 36,0% |
> | **Câu 1** `video_ended` và ≥ 90% (hoặc thiếu độ dài), trên 594 người | 194 → 32,7% |
> | **Câu 1** chỉ xét ≥ 90% phần đã xem, không cần `video_ended` | 199 → 33,5% |
> | **Câu 1** ngưỡng 80% / 95% / 99% | 35,5% / 32,7% / 32,0% |
> | **Câu 1** trên 2.115 tài khoản | 9,2–10,1% |
> | **Câu 2** có tin tự điền, 06/10–30/11, trên 594 người | 35,2% |
> | **Câu 2** bỏ tin tự điền, 06/10–30/11, trên 594 người | 179 → 30,1% |
> | **Câu 2** có tin tự điền, cả giai đoạn, trên 594 người | 37,0% |
> | **Câu 2** bỏ tin tự điền, cả giai đoạn, trên 594 người | 190 → 32,0% |
> | **Câu 2** có tin tự điền, 06/10–30/11, mẫu số 595 (594 người xem video cộng 1 người chỉ chat) | 210/595 → 35,3% |
> | **Câu 2** có tin tự điền, toàn file 05, trên 2.115 tài khoản | 14,1% |
> | **Câu 2** bỏ tin tự điền, toàn file 05, trên 2.115 tài khoản | 269 → 12,7% |
> | **Câu 2** bỏ tin tự điền, 06/10–30/11, trên 2.115 tài khoản | 180 → 8,5% |
>
> Câu 2 còn một hạn chế: mẫu số 594 chỉ gồm người đã mở video, nên tỷ lệ dùng AI là tỷ lệ trong nhóm người đã xem video, không phải trong cả lớp. Phần trăm cho cả lớp phụ thuộc vào việc bạn coi 2.115 tài khoản hay 594 người là "người học".

### Câu hỏi 1: "Bao nhiêu % người học xem hết video?"

- **AI:** khuyên dùng **36,0%** (214/594 người có ≥1 `video_ended`); con số thay thế là 32,7%.
- **Số của chúng tôi:** **41,1%** cặp người × video (2.033/4.950), luật phát thật ≥90%, gộp đoạn trùng, đã lọc N1, khoảng 07/10–30/11. Nếu hỏi theo **người**: 33,4% người mở video (197/590) có ít nhất 1 video xem hết.
- **Khác ở đâu, vì sao, bên nào đúng hơn:**

| Điểm soi | Nhóm | AI | Nhận xét |
|---|---|---|---|
| Luật của con số AI khuyên dùng | phát thật ≥90% | `video_ended` (36,0%) | **AI chọn luật bị đánh lừa.** Kiểm tay có bằng chứng: cặp 6 có `video_ended` nhưng chỉ phát 57% (tua bỏ 83 giây đầu); cặp 8 có `video_ended` nhưng chỉ phát 19% (24 lần tua liên tiếp). Chính AI cũng viết "loại trường hợp tua thẳng tới cuối", nhưng vẫn khuyên dùng 36% |
| Luật của con số 32,7% | phát thật ≥90% | `video_ended` **và** ≥90% | Chặt vô lý: bỏ những cặp phát đủ 90% mà không có `ended` (152 cặp trong số của nhóm, ví dụ cặp 7) |
| 6 video không có độ dài | loại ra (31 cặp) | tính là xem hết nếu có `video_ended` | **Một con số trộn hai luật khác nhau**, không bảo vệ được |
| Cùng luật, cùng đơn vị (theo người, chỉ ≥90%) | **33,4%** (197/590) | **33,5%** (199/594) | **Khớp.** Lệch 2 người là do nhóm lọc 3 tài khoản `dev` (AI nói 2 người trong số đó có xem hết) và tính từ 07/10, còn AI tính từ 06/10. Luật gộp đoạn trùng của hai bên cho cùng kết quả, nên luật của nhóm được kiểm chéo |
| Đơn vị | cặp người × video | Vòng 1 gọi 39,8% là "lượt mở video" | **AI dùng sai tên đơn vị ở vòng 1**, vòng 2 mới sửa thành "cặp". Nếu đúng là tính theo mỗi lượt mở thì ra 22,2% (ngã rẽ N3) |
| Lọc `dev` | có | không | AI đúng ở chỗ tỷ lệ gần như không đổi (35,9%). Khớp với kết luận N1: lọc ít ảnh hưởng tới tỷ lệ, ảnh hưởng nhiều tới bảng xếp hạng |

### Câu hỏi 2: "Bao nhiêu % người học dùng trợ giảng AI?"

- **AI:** vòng 1 là **35,2%** (209/594, **có tính tin bấm nút**); vòng 2, sau khi bỏ tin bấm nút, là **30,1%** (179/594).
- **Số của chúng tôi:** **29,9%** người hoạt động (178/595) có ≥1 tin **tự viết**, khoảng 07/10–30/11. Kể cả tin bấm nút: 35,0%. Toàn bộ kỳ: 39,1%. Chia cho tổng tài khoản: 8,5%.
- **Khác ở đâu, vì sao:**

| Điểm soi | Nhóm | AI | Nhận xét |
|---|---|---|---|
| Tin bấm nút | không tính | vòng 1 **có tính** ("vẫn là người học chủ động bấm") | Nhóm không đồng ý: câu do app tự điền thuộc mức bị động (`bam_nut`, bộ nhãn A). Tính vào làm số tăng 5 điểm (30,1% → 35,2%). AI chỉ tách ra khi bị hỏi ở vòng 2 |
| Mẫu số | **người hoạt động** ở bất kỳ file nào (595) | **người đã mở video** (594) | Hai con số gần bằng nhau (29,9% và 30,1%) nhưng **do tình cờ**: hai mẫu số là hai nhóm người khác nhau. Số của AI trả lời câu "trong những người xem video, bao nhiêu % dùng AI", không phải "trong số người học". Chính AI cũng ghi nhận hạn chế này ở cuối vòng 2 |
| Khoảng thời gian | 07/10–30/11 cho cả tử và mẫu | 06/10–30/11 | Cùng cách nghĩ: cắt về khoảng mọi file đều có ghi (N2) |
| Khẳng định "79 người có chat mà không có video, chỉ vì video chưa được ghi" | | | **Nhóm đã kiểm: đúng.** 78/79 người chỉ chat trước 06/10 (62 người lớp 3A, 14 người lớp 3B, 2 người không ghi nhóm), chỉ 1 người có chat từ 06/10 trở đi |
| Lọc tài khoản | bỏ `dev`, `labcoach-k3` | không lọc | |

### Kết luận đối chiếu

- **AI có thấy ngã rẽ, nhưng không chọn.** Vòng 1, AI tự nêu vấn đề mẫu số (không chia cho 2.115 tài khoản) và khoảng thời gian, rồi đưa ra một khoảng "33–36%". Phải hỏi tới vòng 2, AI mới tách tin bấm nút và mới nói rõ đơn vị.
- **Khi AI có chọn thì chọn sai:** AI khuyên dùng 36% dựa vào `video_ended`, đúng luật mà kiểm tay của nhóm cho thấy bị đánh lừa (cặp 6, cặp 8).
- **Tiêu chí nhóm dùng để nói bên nào đúng hơn:**
  1. Luật chống được các ca kiểm tay (cặp 6, cặp 8).
  2. Một con số chỉ dùng một luật (AI trộn luật cho 6 video không có độ dài).
  3. Tử số và mẫu số cùng nhóm người, cùng khoảng thời gian.
  4. Tin "dùng AI" phải là tin người học tự viết.

  Theo bốn tiêu chí này, số của nhóm bảo vệ được hơn.
- **Chỗ AI đúng và nhóm học được:** khẳng định về 79 người chat là đúng. Luật gộp đoạn trùng cho cùng kết quả với nhóm (33,5% so với 33,4%), nên luật của nhóm cũng được kiểm chéo.

## Dashboard (Bước 5)

**Ảnh dashboard:** [`dashboard/dashboard.png`](dashboard/dashboard.png) · **Nguồn:** [`dashboard/dashboard.html`](dashboard/dashboard.html). File HTML chỉ chứa số đã tổng hợp; biểu đồ chấm chỉ có ngày học và vị trí giây của mỗi tin, không có chữ người học.

### A. Tổng quan (tối đa 6 thẻ)

| Thẻ | Con số | Định nghĩa | Mẫu số | Output hay outcome |
|---|---|---|---|---|
| North Star · Bài học xong / người / tuần | **0,58** (tuần 16/11) · so với 0,31 (09/11) và 0,24 (23/11) | Người × ngày học xem hết ≥50% số video của ngày đó | Người có hành vi học trong tuần (199 người tuần 16/11) | Outcome (gần) |
| Xem hết video | **41,1%** · so với luật `video_ended` 40,0%; chỉ tính cặp đã bấm phát: 69,0% | Phát thật (gộp trùng) ≥90% độ dài | 4.950 cặp người × video đã mở | Outcome (gần) |
| Activation trong 7 ngày | **32,9%** · so với 21,2% nếu tính từ ngày tạo tài khoản | Xem hết ≥1 video trong 7 ngày từ lần học đầu | 532 người hoạt động đủ 7 ngày theo dõi | Outcome (gần) |
| Retention tuần 1 | **41,0%** · tuần 2: 33,2%; theo phiên: 26,8% | Có hành vi học ở tuần ngay sau tuần học đầu | 529 người có tuần đầu ≤ 16/11 | Outcome |
| Dùng trợ giảng AI (tự viết) | **29,9%** · kể cả bấm nút 35,0% | ≥1 tin tự viết, **không** tính tin bấm nút | 595 người hoạt động | Output |
| Viết Sổ hiểu bài | **8,5%** · mở sổ 36,3% | Viết ≥1 ý chính | 317 người hoạt động từ 17/11 | Outcome (gần) |

Không thẻ nào đo trực tiếp "hiểu bài", vì log không ghi kết quả câu hỏi bật lên (xem Chặng 1). Bốn thẻ đánh dấu "Outcome (gần)" là dấu vết gần nhất với việc người học **nhận được nội dung** hoặc **tự diễn đạt lại**.

### B. Theo tính năng
- **Video:** đường "còn đang phát tới mốc x%" cho thấy chỗ tụt lớn nhất là **trước giây đầu tiên**: 2.005/4.950 cặp (40,5%) mở video mà không phát giây nào. Đã bấm phát thì 69% xem tới cuối, và đường gần như phẳng. Tỷ lệ xem hết giảm mạnh theo độ dài video (chỉ tính cặp đã bấm phát): dưới 3 phút 87% · 3–5 phút 75% · 5–7 phút 48% · từ 7 phút 20%.
- **Trợ giảng AI:** biểu đồ chấm theo ngày học × giây trong video, xanh là tự viết, cam là bấm nút (526/1.656 tin = 31,8%). Tin tự viết dồn ở **ngày học 1** (334 tin) và ở **đầu video**: một phần tư số tin gửi trong 8 giây đầu, trung vị ở giây 125. Từ ngày học 10 trở đi gần như không ai hỏi. Giờ cao điểm là 9h, 14h–15h và 22h. 316 tin không có vị trí.
- **Sổ hiểu bài:** từ 17/11, mỗi ngày có khoảng 4–11 người mở sổ, riêng 27/11 có 45 người. Phễu: 317 người hoạt động → 115 mở sổ (36%) → 27 viết (9%) → 17 viết lại sau nhận xét (5%). Trong 27 người viết, 25 người thuộc AI20K Level 3-4.

### C. Phân nhóm người dùng (điền ở Chặng 4)

### Ba insight

| # | Điều thấy (có số) | Vì sao có thể như vậy | Nên làm gì hoặc kiểm gì tiếp |
|---|---|---|---|
| 1 | **40,5% cặp người × video (2.005/4.950) mở video mà không phát giây nào.** Đã bấm phát thì 69% xem hết. Video từ 7 phút chỉ 20% xem hết, so với 87% ở video dưới 3 phút (**H2 đúng**) | (a) Người học bấm qua danh sách để xem trước có gì. (b) Có thể `video_opened` được ghi khi trình phát chỉ được nạp (lướt qua phần, chuyển phần), chưa phải khi người học bấm phát. Cặp 4 trong phần kiểm tay chỉ có đúng một dòng `video_opened`. (c) Video dài vượt quá khoảng thời gian người học có trong một lần vào app | Hỏi đội kỹ thuật khi nào `video_opened` được bắn. Nếu cần, thêm sự kiện `video_play_started` để tách "mở" và "bấm phát". Thử cắt các video từ 7 phút thành nhiều đoạn dưới 5 phút, rồi so tỷ lệ xem hết |
| 2 | **Chỉ 13,5% lần mở bài N đầu tiên diễn ra trước ngày đỉnh của bài N trong nhóm lớp**; 41,0% đúng ngày đỉnh, 45,5% sau đó (2.018 cặp người × bài) | Người học dùng Preclass **trong hoặc sau** buổi lớp (học bù) nhiều hơn là học **trước**, trái với định vị của sản phẩm. Cũng có thể "ngày đỉnh" chính là ngày học, và đỉnh 9h là giờ lên lớp | Xin lịch buổi lớp thật để xác nhận. Nếu đúng, thử nhắc học trước vào khung 22h–23h tối hôm trước (khung đã có sẵn người học), rồi đo % bài được mở trước ngày học |
| 3 | **H1 (chưa đủ để kết luận nhân quả):** người tự viết ≥1 tin cho AI có retention tuần 1 **63,2%** (98/155) so với **31,9%** (119/373) ở người không viết, và xem hết trung bình 7,5 so với 1,7 video. Chỉ so người có ≥3 ngày học thì vẫn là 10,8 so với 4,1 video. **H3 không được ủng hộ:** người viết sổ học lại vào ngày sau 59% (16/27), người chỉ mở sổ 63% (55/88) | H1: người chăm thì làm mọi thứ nhiều hơn, nên dùng AI có thể là **dấu hiệu** của người chăm chứ chưa chắc là **nguyên nhân**. H3: mẫu quá nhỏ (27 người) và sổ mới ra 13 ngày | H1: so trong cùng nhóm hoạt động ở Chặng 4, và đọc nhãn A (Chặng 3) để xem người dùng AI có hỏi sâu thật không. Muốn biết nhân quả thì cần thí nghiệm: ví dụ bật Ducky hỏi ngược ở một nửa số bài. H3: đo lại sau 4 tuần |

**Giả thuyết ở Bước 1 được kiểm:** H1 **có tương quan mạnh, chưa đủ data để nói nhân quả** · H2 **đúng** · H3 **sai hoặc chưa đủ data** (n=27, chênh lệch đi ngược chiều dự đoán).
