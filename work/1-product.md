# Chặng 1 · Hiểu sản phẩm

> Số trong file này tính trên **toàn bộ data, chưa lọc tài khoản test/UAT** (lọc là việc của Chặng 2). Mục đích ở đây chỉ là nhìn **hình dạng** của dấu vết và nhịp.
> Script để chạy lại: [`analysis/stage1_cadence.py`](analysis/stage1_cadence.py), [`analysis/stage1_cohorts.py`](analysis/stage1_cohorts.py), [`analysis/stage1_traces.py`](analysis/stage1_traces.py) (chạy `python <script> ../../data` trong thư mục `work/analysis/`).

## Bản đồ dấu vết (Bước 1)

| Bước bạn làm | File và sự kiện | Cột quan trọng | Dấu vết này nói được gì, không nói được gì |
|---|---|---|---|
| 1a. Đăng nhập, vào **Lớp học AI**, chọn module | `02_app_sessions`: `logged_in`, `session_started`, `view_opened` (`man_hinh = classroom`) | `thoi_diem_vn`, `thiet_bi`, `man_hinh` | **Nói được:** vào app lúc nào, bằng thiết bị gì, mở màn nào. **Không nói được:** chọn module/bài nào (02 không có cột bài). **Có thể nói sai:** file 02 chỉ ghi từ 25/09, nên 75/299 người có chat **không có dòng nào** ở 02. Không có trong 02 không có nghĩa là không dùng app. |
| 1b. Xem video ít nhất 3 phút | `04_video_events`: `video_opened` → nhiều dòng `video_segments_flushed` → (có thể) `video_seeked`, `video_ended` | `mo_tu_giay`, `cac_doan_da_xem`, `ly_do_ghi`, `toc_do_phat`, `so_lan_chuyen_tab`; độ dài lấy từ `03_videos.do_dai_giay` | **Nói được:** những đoạn (giây) trình phát đã phát. **Không nói được:** người học có nhìn màn hình không. 62% số lần gửi đoạn (18.197/29.373) có lý do là `hidden` (chuyển tab hoặc thu nhỏ). **Có thể nói sai:** (1) `video_ended` chỉ có nghĩa là trình phát chạy tới giây cuối: 115/2.001 cặp người×video có `video_ended` nhưng phần thật sự phát (đã gộp đoạn trùng) dưới 90%, 72 cặp dưới 50%. 70 cặp tua thẳng tới ≥95% độ dài. (2) Cộng thẳng các đoạn mà không gộp đoạn trùng thì 956/2.987 cặp vượt 100% độ dài video. |
| 2. Trả lời câu hỏi bật lên giữa video | **Không có sự kiện riêng.** Chỉ thấy gián tiếp: `04.video_seeked` với `tua_qua_cau_hoi = 1` (tua vượt câu hỏi, 27 dòng); trả lời **sai** rồi bấm nút thì sinh ra tin "Vì sao mình chọn sai câu này?" ở `05` (105 tin), kèm `dang_lam_bai` | `tua_qua_cau_hoi`, `05.dang_lam_bai`, `lan_hoi_thu_ve_cung_cau` | **Không nói được:** người học đã trả lời chưa, đúng hay sai. Đây là chỗ **gần nhất với "hiểu bài"** mà log lại không ghi. Trả lời đúng thì gần như không để lại dấu vết nào. |
| 3. Hỏi trợ giảng **Snoop** | `05_tutor_chat`: `kenh = video_question`, `kieu = question`, `agent_tra_loi = Trợ giảng Snoop` | `cau_hoc_vien_viet`, `cau_ai_tra_loi`, `ngay_hoc`, `vi_tri_trong_video_giay`, `do_tre_ms` | **Nói được:** hỏi gì, ở giây nào của bài, AI trả lời gì, mất bao lâu. **Không nói được:** câu trả lời có giúp người học hiểu không (không có nút đánh giá, không có dấu vết "đã hiểu"). **Dễ nối sai:** cột `video` ở 05 là tên bản lời giảng (`Day04/d04-r2-v01.txt`), không trùng mã video ở 03/04, nên phải nối theo `ngay_hoc`. |
| 4. Bạn học AI lên tiếng, mình trả lời | Lời AI hiện ra: `06_ai_classmate_messages` (mỗi lần hiện là một dòng). Mình trả lời: `05` với `kenh = video_discussion_reply`, `kieu = reply` | `06.agent`, `06.loi_ai_ma`, `05.dang_tra_loi_loi_ai_ma` (nối với `loi_ai_ma`, chỉ có từ 23/09) | **Nói được:** lời nào hiện ra lúc nào, người học có trả lời không. **Có thể nói sai:** "hiện ra" không có nghĩa là "đã đọc". Cùng một lời **hiện lại khi xem lại đoạn đó**, nên đếm dòng 06 sẽ thổi phồng số lần bạn học AI được thấy. 16.577 lời hiện ra mà chỉ có 223 tin trả lời (≈1,3%). |
| 5. Bôi đen câu gợi ý trên slide rồi bấm hỏi | Không có sự kiện "bấm nút". Chỉ có tin ở `05` với `cau_hoc_vien_viet` bắt đầu bằng "giải thích giúp mình đoạn này trong bài giảng: …" (434 tin) | `cau_hoc_vien_viet` (phải nhận ra qua mẫu chữ) | **Có thể nói sai:** trong log, câu do app tự điền trông giống hệt câu người học tự gõ. 434 tin bôi đen + 105 tin nút "chọn sai" = 539/2.213 tin (24%) là câu do nút sinh ra. Đếm "số câu hỏi" mà không tách ra thì mức chủ động bị thổi phồng. Người học dán nguyên câu gợi ý thì không phân biệt được. |
| 6. Mở **Sổ hiểu bài**, viết một ý, nhờ Snoop nhận xét | `08_notebook_events`: `so_hieu_bai_opened` → `so_hieu_bai_reviewed` → `so_hieu_bai_closed`. Bản viết: `07_notebook_entries` | `08.so_y_da_viet`, `08.lan_nho_nhan_xet`, `08.so_giay`; `07.hoc_vien_viet`, `07.snoop_nhan_xet`, `07.so_lan_nho_nhan_xet` | **Nói được:** viết ý nào, nhờ nhận xét mấy lần, Snoop khen gì và bảo sửa gì. **Không nói được:** 07 **chỉ giữ bản cuối**, nên không thấy người học sửa gì giữa các lần nhờ nhận xét. **Có thể nói sai:** `so_hieu_bai_closed` chỉ có 19 dòng so với 499 lần mở, nên `so_giay` (thời gian mở sổ) gần như không dùng được. Sổ chỉ có từ 17/11: 116 người mở sổ, 28 người có ý đã viết. |
| (thêm) Đọc câu trả lời, suy nghĩ, ghi ra giấy | Không có | — | Phần "hiểu" diễn ra trong đầu người học thì **không để lại dấu vết nào**. Dấu vết gần nhất là hành động **sau** đó: hỏi tiếp sâu hơn, viết lại ý trong sổ, trả lời đúng câu ôn. |

### Người 1 · Ngày 2 · Xác định bài toán cho AI

| Ảnh 1 · Trả lời Ducky, Snoop nhận xét | Ảnh 2 · Câu hỏi nhanh giữa bài (chọn sai) |
|---|---|
| ![](./img/snoop-1.png) | ![](./img/snoop-2.png) |

**Chuyện gì đã xảy ra:**
- **Ảnh 1:** Ducky Hay Hỏi tự lên tiếng: "ba mức Rule, Workflow với Agent khác nhau ở chỗ nào?". Mình trả lời bằng ý của mình (rule là if-else, workflow có plan, agent tự suy nghĩ). Người đáp lại **không phải Ducky mà là Snoop**: Snoop nói "gần đúng nhưng hơi chung chung" rồi chỉnh lại từng mức.
- **Ảnh 2:** câu hỏi nhanh "Câu nào mô tả một bài toán, không phải giải pháp?". Mình chọn C (sai), app giải thích vì sao B đúng, rồi hiện nút **"Hỏi Snoop"**. Bấm nút thì khung chat ghi "Đang hỏi về câu hỏi nhanh: …".

**Câu trả lời đó có giúp mình hiểu không, vì sao** (Người 1): **Có, phần lớn.** Snoop không chỉ khen hay chê. Snoop chỉ ra đúng chỗ mình còn mơ hồ: mình nói agent "tự suy nghĩ và đưa ra giải pháp", còn Snoop chỉnh thành agent "tự lập kế hoạch và hành động trong vòng lặp", và workflow là "con người vẫn nắm các bước". Đó là điểm phân biệt mình chưa nói ra. Còn thiếu hai điều: (1) không có ví dụ cụ thể cho từng mức, nên mình hiểu định nghĩa nhưng chưa chắc áp dụng được vào tình huống; (2) câu "workflow là quy trình có AI hỗ trợ" dễ gây hiểu nhầm là workflow phải có AI. Sau câu trả lời, app không hỏi lại mình "đã rõ chưa", nên **log không biết mình có hiểu hay không**.

### Người 2 · Ngày 1 · AI & LLM Foundation

| Ảnh 3 · Hỏi về temperature | Ảnh 4 · Hỏi về số token trong tiếng Việt |
|---|---|
| ![Câu hỏi về temperature và phản hồi của Snoop](./img/snoop-3.png) | ![Câu gợi ý trên slide và phản hồi của Snoop về token](./img/snoop-4.png) |

- **Ảnh 3:** Người học gửi câu gợi ý “Khi nào mình nên đặt temperature bằng 0?”. Snoop giải thích rằng đặt bằng 0 giúp đầu ra ổn định hơn giữa các lần chạy và độ ổn định không bảo đảm câu trả lời đúng.
- **Ảnh 4:** Người học chọn câu gợi ý “Vì sao tiếng Việt thường tốn nhiều token hơn tiếng Anh?”. Snoop giải thích rằng số token phụ thuộc cách tokenizer chia văn bản và gợi ý dùng bộ đếm của đúng model.

**Nhận xét của Người 2:** “Snoop trả lời đúng ý, đúng chỗ đang mắc, chỗ còn đang mơ hồ.”

**Bằng chứng dùng thử.** Bốn ảnh trong `work/img` ghi nhận lượt trả lời Ducky được Snoop phản hồi, lượt hỏi sau câu hỏi nhanh và hai lượt hỏi từ gợi ý trên slide. Hồ sơ còn cần ảnh câu tự soạn gửi trực tiếp cho Snoop của từng người. Các ảnh đang mở tab Trao đổi. Việc hai người đã viết một ý và nhờ nhận xét trong Sổ hiểu bài cần xác nhận riêng.

**Đối chiếu ảnh với data (dùng thử xong, quay lại log):**

| Thấy trên app | Trong data | Ý nghĩa cho việc đo |
|---|---|---|
| Trả lời **Ducky** nhưng **Snoop** đáp (ảnh 1) | `05`: `kieu = reply`, `agent_duoc_goi = Ducky Hay Hỏi`, `agent_tra_loi = Trợ giảng Snoop`. Trong 124 tin trả lời Ducky, **60 tin do Snoop đáp** (Naveen: 29/79) | Muốn đếm "trò chuyện với bạn học AI" thì phải dùng `agent_duoc_goi`, không dùng `agent_tra_loi` |
| Chọn đáp án câu hỏi nhanh, **đúng hay sai**, kèm lời giải (ảnh 2) | **Không có sự kiện nào** ghi lựa chọn hay kết quả | Xác nhận lỗ hổng ở dòng 2 của bản đồ dấu vết: dấu vết gần với "hiểu bài" nhất lại không được ghi |
| Nút "Hỏi Snoop" sau khi chọn sai (ảnh 2) | `05`: tin "Vì sao mình chọn sai câu này?" (105 tin, 93 tin có `dang_lam_bai = da_lam`) | Đây là câu **do nút sinh ra** (`bam_nut`), không phải người học tự hỏi. Cũng là dấu vết gián tiếp duy nhất cho "đã trả lời sai" |
| Gửi câu hỏi từ gợi ý trên slide (ảnh 3–4) | `05.cau_hoc_vien_viet`: 434 tin bắt đầu bằng mẫu “giải thích giúp mình đoạn này trong bài giảng” | Dùng mẫu câu để nhận diện tin có khả năng do app điền sẵn khi đo mức độ tự đặt câu hỏi |
| 🔥 chuỗi ngày học (đang 0), "Đã khôi phục phiên học", "Đang đồng bộ trực tiếp", nhãn "grounded key fact", bộ đếm "Sổ hiểu bài 0/3", mốc Quiz/Mini lab trên dòng thời gian bài | Không có trong data (bản xuất 30/11 cũ hơn app) | **Phát hiện:** app hiện đã có chuỗi ngày học (streak). Nếu có log streak thì đo nhịp và retention dễ hơn nhiều, nhưng data này chưa có |
| Bài Ngày 2 là **bài giảng dạng slide có lồng tiếng**, chia 6 phần trên một dòng thời gian, có nút "Chuyển phần tiếp theo" | `04` ghi theo mã video; `05.video` ghi tên bản lời giảng (`Day02/...txt`) | Một "bài" trên app có thể gồm nhiều video ở 03/04, nên "xem hết bài N" phải gộp nhiều video theo `ngay_hoc` |

## Core Action Card (Bước 2)

**Core job của người học:** Đến buổi lớp đã nắm được ý chính của bài hôm đó, để theo kịp và tham gia được trên lớp (hỏi, trả lời, làm lab). Không có Preclass thì người học vẫn phải làm việc này, bằng slide, tài liệu, hoặc vào lớp mà không chuẩn bị gì.

| | Core action (ai · làm gì · với cái gì · thế nào là xong) | Core value event | Vì sao không phải chỉ là thao tác |
|---|---|---|---|
| Cả Preclass | **Người học của một lớp đang chạy** · chuẩn bị cho **ngày học N** · xem hết ít nhất 50% video có độ dài của bài **và** tự viết một câu hỏi, câu trả lời về bài hoặc một ý trong sổ trước buổi lớp. | Người học **tự giải thích được ý chính** của bài N trước giờ lớp. File 07 có bản viết và nhận xét của Snoop, còn log thiếu điểm kiểm tra hiểu ý và giờ lớp. Chặng 2 đo tiến độ video và theo dõi riêng hành vi tự xử lý ý. | Mở app hay mở video cho biết người học đã tới. Ví dụ, 38,8% người có hoạt động chỉ xuất hiện đúng một ngày, nên số lượt mở cần được đối chiếu với hành vi học. |
| Xem video | Người học · xem video của bài ngày N · **xong** khi phần video đã phát, sau khi gộp đoạn trùng, đạt ít nhất 90% độ dài video (luật N3 ở Chặng 2). | Đã tiếp nhận phần lớn nội dung của video. Log độ phủ phát là chỉ báo gần. | `video_opened` ghi lần mở và có thể chưa phát video. Tua tới cuối có thể sinh `video_ended`. Có 115/2.001 cặp báo đến cuối nhưng phần đã phát dưới 90%. |
| Trợ giảng AI | Người học · **tự viết** một câu hỏi hoặc một câu trả lời về nội dung bài (không tính câu do nút sinh ra, không tính tin cộc lốc) · gửi Snoop hoặc bạn học AI · **xong** khi nhận được câu trả lời đúng ý **và** người học đi tiếp: hỏi sâu hơn về cùng ý, nêu ý riêng, hoặc chuyển sang ý khác mà **không phải hỏi lại** cùng câu | Một thắc mắc của người học **được gỡ**: họ hiểu ra và học tiếp. Log không ghi trực tiếp điều này. Dấu vết gần nhất: có tin `hoi_sau`/`neu_y_rieng` nối tiếp (Chặng 3), `lan_hoi_thu_ve_cung_cau` không tăng | "Gửi tin cho AI" và "AI đã trả lời" chỉ là **output**. 24% tin là câu do nút tự điền. Người học hỏi lại nhiều lần có khi vì AI trả lời chưa đúng ý. Nhắn nhiều chưa chắc là được lợi nhiều |
| Sổ hiểu bài | Người học · **viết lại một ý chính bằng lời của mình** · trong Sổ hiểu bài · **xong** khi đã nhờ Snoop nhận xét **và** bản cuối được nhận xét là đã đúng (hoặc đã sửa lại theo nhận xét) | Người học diễn đạt đúng ý chính bằng lời của mình (dạng "tự giải thích", rất gần với "hiểu bài") | Mở tab sổ chưa phải là dùng: 116 người mở sổ nhưng chỉ 28 người có ý đã viết. Giá trị nằm ở **bản viết và vòng nhận xét**, không nằm ở lượt mở |

**Với sản phẩm AI, "AI đã trả lời" chưa phải là xong.** Chúng tôi coi một lượt hỏi đáp là "xong việc" khi người học **làm được gì đó sau câu trả lời**: hỏi sâu hơn, tự nêu ý, viết lại đúng trong sổ, hoặc không phải hỏi lại cùng câu. Data **không có dấu vết trực tiếp** cho việc này (không có nút "đã hiểu", không ghi kết quả câu hỏi bật lên). Vì vậy phải **tự suy** từ hành vi sau đó. Đây là lỗ hổng tracking lớn nhất, sẽ nêu lại ở Chặng 4.

## Kết luận nhịp (Bước 3)

> Với người học Preclass, core action **“học xong bài của ngày học N”** có thể tập trung theo từng đợt học của mỗi lớp. Căn cứ là lượt mở bài thường dồn quanh một số ngày, và trong 80,9% cặp người×tuần có hoạt động, người học chỉ xuất hiện 1–2 ngày. **Nhịp đo phù hợp là theo tuần của khoá học**, với đơn vị hành vi là bài của ngày học N. Đo theo ngày dễ bỏ qua việc người học mở nhiều bài trong cùng một ngày. Lượt mở bài là dấu vết dùng để suy ra nhịp và chưa đủ để xác nhận đã học xong.

Các quan sát dưới đây dùng `01_learners.csv`, `02_app_sessions.csv`, `04_video_events.csv` và `05_tutor_chat.csv` trước khi lọc tài khoản test/UAT.

1. **Hoạt động tập trung thành từng đợt.** Số người hoạt động theo tuần (gộp 02, 04, 05) là 93 vào tuần 14/09, 80 vào tuần 12/10, 76 vào tuần 02/11, **403** vào tuần 09/11, 205 vào tuần 16/11, 248 vào tuần 23/11 và 86 vào tuần 30/11. Các tuần còn lại có 8–16 người. Trong toàn bộ dữ liệu, 484/594 người mở video thuộc lớp `AI20K Level 3-4`. Lượt mở bài của `3A` và `3B` tập trung vào 14–15/10.
2. **Nhiều bài được mở tập trung quanh một ngày.** Với `AI20K Level 3-4`, “ngày đỉnh” là ngày có nhiều người mở bài nhất. Bài 1–2 đạt đỉnh vào 09/11, bài 3–4 vào 10/11, bài 5–7 lần lượt vào 12–14/11 và bài 8–11 lần lượt vào 16–19/11. Với các bài 3, 6, 8 và 11, **69–88%** người mở từng bài có ít nhất một lượt mở trong khoảng ±1 ngày quanh ngày đỉnh. Dữ liệu không có lịch buổi lớp để đối chiếu các mốc này.
3. **15,3% cặp người×bài mở lần đầu trước ngày đỉnh.** Gộp hai lớp `AI20K Level 3-4` và `AI20K Level 2`, trên 1.882 cặp người×bài có lượt mở, 288 cặp (**15,3%**) mở lần đầu trước ngày đỉnh, 741 cặp (39,4%) mở đúng ngày, 361 cặp (19,2%) mở sau 1–2 ngày và 492 cặp (26,1%) mở sau hơn 2 ngày. Một giả thuyết cần kiểm ở Chặng 2 là có người dùng Preclass để học bù.
4. **Lượt mở video đạt đỉnh lúc 9h.** Trong các ngày thứ Hai đến thứ Sáu từ 09–28/11, khung 9h có **1.114 lượt**, khoảng gấp đôi khung 23h (549 lượt). Hai khung có nhiều lượt tiếp theo là 14h (533) và 22h (489). Dữ liệu giờ mở cho thấy thời điểm truy cập, còn mục đích của từng lượt mở cần thêm thông tin để xác định.
5. **Người học thường mở nhiều bài trong một ngày.** Trong 1.252 cặp người×tuần có hoạt động, **59,1%** chỉ hoạt động đúng một ngày và **80,9%** hoạt động tối đa hai ngày. Trong 1.980 cặp người×ngày có mở video, **1.079 cặp (54,5%)** mở từ hai bài khác nhau trở lên. Trung vị mỗi người có hoạt động là 2 ngày và 1 tuần.

**Nhịp quan sát được khớp một phần với dự đoán.** Hoạt động tập trung thành đợt, phù hợp với cách đo theo tuần khoá học. Phần ít ngờ tới là chỉ 15,3% cặp người×bài mở lần đầu trước ngày có nhiều lượt mở nhất. Ở Chặng 2, có thể đo active và retention theo tuần khoá học, rồi theo dõi riêng tỷ lệ mở bài trước ngày đỉnh. Muốn biết tỷ lệ học trước buổi lớp cần có lịch lớp và dấu vết hoàn thành bài.

**Ghi chú cho Chặng 2** (các phát hiện khi đọc data ở Chặng 1):
- `01_learners.nhom_lop` có 9 nhóm. `dev` (5 tài khoản), `labcoach-k3` (21) và `(không ghi)` (53) cần được xem xét ở N1. Ba tài khoản `dev` có lượt mở video ở 15 ngày học khác nhau, trải từ bài 1 đến bài 27.
- Các file bắt đầu ghi ở những ngày khác nhau (05 từ 16/09, 02 từ 25/09, 04 từ 06/10, 08 từ 17/11). Điều này ảnh hưởng trực tiếp tới N2 và N4.
