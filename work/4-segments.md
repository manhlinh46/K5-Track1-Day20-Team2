# Chặng 4 · Phân nhóm, pro user, trả lời sếp

## 1. Định nghĩa nhóm

Phạm vi gồm **595 người hoạt động từ 07/10 đến 30/11/2026**, theo giờ Việt Nam. Một ngày hoạt động có ít nhất một dấu vết ở file 02, 04, 05, 06, 07 hoặc 08. Tuần lịch bắt đầu thứ Hai. Dùng các luật lọc, nhận diện mẫu tin do nút sinh và tính xem hết từ Chặng 2. [Script tính](analysis/stage4_segments.py) · [Luật chung](analysis/common.py)

| Nhóm | Định nghĩa tính được | Số người | % trên 595 |
|---|---|---:|---:|
| Ghé qua | Có dưới 4 ngày hoạt động hoặc chỉ hoạt động trong 1 tuần lịch. | 404 | 67,9% |
| Học đều | Có ≥4 ngày hoạt động qua ≥2 tuần lịch, đồng thời có dưới 5 tin tự viết, dưới 2 lượt trả lời bạn học AI và chưa viết ý nào trong sổ. | 135 | 22,7% |
| Học chủ động (pro user) | Có ≥4 ngày hoạt động qua ≥2 tuần lịch và đạt ít nhất một ngưỡng trong ba ngưỡng sau: ≥5 tin tự viết, ≥2 lượt trả lời bạn học AI, ≥1 ý trong sổ. | 56 | 9,4% |

Ngưỡng 4 ngày qua 2 tuần đòi hỏi có hoạt động ở tuần khác. Các ngưỡng chat đòi hỏi lặp lại hành vi, còn một ý đã lưu đủ để tính dùng sổ vì Sổ hiểu bài chỉ xuất hiện từ 17/11. Chỉ tính tin tự viết theo hai mẫu nút của Chặng 2. Lượt trả lời bạn học AI có `kieu=reply`, `kenh=video_discussion_reply` và bỏ tin mẫu nút.

**Kiểm tra tài khoản và dấu vết.** Đã loại `dev` và `labcoach-k3` theo `01.nhom_lop`. Cả 56 pro user đều có nhóm lớp, gồm 53 ở AI20K Level 3-4, hai ở 3B và một ở 3A. Có một người chỉ gửi tin bấm nút và đủ điều kiện nhờ viết sổ. Trong nhóm pro có 22 cặp người × video phát tín hiệu kết thúc nhưng độ phủ phần đã phát dưới 90%. Những cặp này bị loại khỏi số xem hết. Log ghi phần video đã phát, còn sự chú ý của người học chưa đo được.

## 2. So sánh ba tính năng

| Nhóm | Video | Trợ giảng AI | Sổ hiểu bài |
|---|---|---|---|
| Ghé qua | **70/404 (17,3%)** xem hết ≥1 video. Tổng 321 cặp hoàn tất, trung bình 0,8 video/người. | **85/404 (21,0%)** gửi ≥1 tin tự viết. Tổng 360 tin, 22 lượt trả lời bạn học AI. | **14/141 (9,9%)** viết ≥1 ý. Có 53 người mở và 36 ý lưu. |
| Học đều | **80/135 (59,3%)** xem hết ≥1 video. Tổng 1.046 cặp hoàn tất, trung bình 7,7 video/người. | **40/135 (29,6%)** gửi ≥1 tin tự viết. Tổng 85 tin, 6 lượt trả lời bạn học AI. | **0/126 (0,0%)** viết. Có 36 người mở. |
| Học chủ động | **47/56 (83,9%)** xem hết ≥1 video. Tổng 666 cặp hoàn tất, trung bình 11,9 video/người. | **53/56 (94,6%)** gửi ≥1 tin tự viết. Tổng 685 tin, 140 lượt trả lời bạn học AI. | **13/50 (26,0%)** viết ≥1 ý. Có 26 người mở và 67 ý lưu. |

Mẫu số video và AI gồm toàn bộ người trong nhóm. Xem hết tính một lần cho mỗi cặp người × video có độ dài xác định và đã phát ít nhất 90% thời lượng khác nhau. Mẫu số sổ gồm người trong nhóm có hoạt động từ 17/11 đến 30/11. [Dashboard, phần C](dashboard/dashboard.html)

## 3. Chân dung 4 pro user

Chọn người có nhiều tin tự viết nhất, người có nhiều lượt trả lời bạn học AI nhất, và hai người viết nhiều ý trong sổ nhất trong số có ít nhất năm phản hồi AI để chấm. Cả bốn thuộc AI20K Level 3-4. Rà toàn bộ dấu vết của bốn người trong 04, 05, 07 và 08. Vị trí chat là giây trong video ở file 05, còn số video hoàn thành lấy riêng từ 04 và 03.

| Mã | Nhịp và dấu vết | Cách dùng AI | Phân công soát |
|---|---|---|---|
| `HV2F457E` | 15 ngày qua 3 tuần, dấu vết nhiều nhất lúc 18–23h. Xem hết 4/17 video có dấu vết. Mở sổ hai lần, chưa lưu ý. Chat nhiều ở bài 1 và 7, trung vị vị trí 0 giây trên 47 tin có mốc. | Hỏi nghĩa và xin ví dụ đời thường, xen lời chào, yêu cầu hỗ trợ và câu hỏi lặp. **3/49** tin hỏi sâu hoặc nêu ý riêng, nên lượng chat cao chủ yếu phản ánh trao đổi cơ bản. | Người 1 |
| `HV2CCF09` | 5 ngày qua 2 tuần, dấu vết tập trung vào sáng và tối. Xem hết 21/24 video có dấu vết. Không có dấu vết sổ. Chat chủ yếu ở bài 5 và 8. Có mốc ở 8/38 tin, trung vị 81 giây. | Có 30 lượt trả lời bạn học AI. Nhiều câu trả lời ngắn, đồng thời có lập luận về rủi ro hoàn phí và cách tránh thực hiện hai lần. **10/38** tin hỏi sâu hoặc nêu ý riêng. | Người 1 |
| `HVFE6ABE` | 15 ngày qua 3 tuần, dấu vết nhiều nhất lúc 06–11h. Xem hết 53/57 video có dấu vết. Viết 19 ý, nhờ nhận xét 29 lần và bấm nghe lại 10 lần. Chat nhiều ở bài 1 và 7, trung vị 178 giây trên 45 tin có mốc. | Có 28 tin bấm nút, kể cả hỏi vì sao chọn sai và giải thích slide. Trong phần tự viết, có ví dụ đối chiếu và câu hỏi đào sâu. **9/51** tin hỏi sâu hoặc nêu ý riêng. | Người 2 |
| `HV7136A2` | 8 ngày qua 2 tuần, dấu vết chủ yếu lúc 06–17h. Xem hết 11/19 video có dấu vết. Viết 7 ý, nhờ nhận xét 13 lần và bấm nghe lại 4 lần. Tin chat ở bài 1 và 4, trung vị 115 giây trên 9 tin có mốc. | Dùng ví dụ cụ thể để giải thích cách viết yêu cầu và hỏi cách phân biệt các khái niệm. Có một lượt nhờ AI trả lời hộ. **4/13** tin hỏi sâu hoặc nêu ý riêng. | Người 2 |

Giờ cao điểm trong bảng tính theo số dấu vết. Bốn hồ sơ được chọn có chủ đích để xem các cách dùng khác nhau trong nhóm, nên tỷ lệ từ bốn người chỉ mô tả các hồ sơ này.

Hai người viết sổ dùng nó để diễn giải lại bài. Chẳng hạn, `HV7136A2` tự đặt ví dụ cho vòng lặp dự đoán token. Ở ý về mốc kiến thức, bản lưu của `HVFE6ABE` còn lẫn mốc dữ liệu huấn luyện với giới hạn token đầu ra. File 07 giữ bản cuối và số lần nhờ nhận xét, nên chưa thấy được người học đã sửa ý nào giữa các lần.

### Nhãn A của toàn bộ 151 tin

| Mã | `coc_loc` | `ngoai_bai` | `bam_nut` | `dap_ngan` | `tu_hoi` | `hoi_sau` | `neu_y_rieng` | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `HV2F457E` | 8 | 10 | 1 | 2 | 25 | 2 | 1 | 49 |
| `HV2CCF09` | 0 | 0 | 0 | 25 | 3 | 1 | 9 | 38 |
| `HVFE6ABE` | 0 | 0 | 28 | 1 | 13 | 3 | 6 | 51 |
| `HV7136A2` | 0 | 0 | 1 | 2 | 6 | 1 | 3 | 13 |
| **Tổng** | **8** | **10** | **30** | **30** | **47** | **7** | **19** | **151** |

Có **26/151 tin (17,2%)** hỏi sâu hoặc nêu ý riêng. EmbeddingGemma 2 chạy cục bộ theo V2 của Chặng 3 để tạo nhãn ban đầu. Codex rà theo nội dung và lượt trước, điều chỉnh 75 nhãn. Ví dụ `T01441` có lý do và đối chiếu cụ thể cho việc gửi email nên được đổi từ `coc_loc` sang `neu_y_rieng`. Kết quả rà do Codex lập, và hai cặp hồ sơ ở bảng trên là phần phân công để hai thành viên tự đối chiếu. [CSV nhãn theo mã tin](analysis/stage4-pro-user-labels.csv)

### Chấm 5 phản hồi AI cho mỗi người

Chấm sơ bộ theo hai tiêu chí: có đáp đúng ý hỏi hoặc phản hồi đúng lập luận đang trao đổi, và có giải thích rõ. Ghi riêng những câu AI từ chối do ngữ cảnh. Mỗi hồ sơ chọn năm phản hồi theo các kiểu trao đổi khác nhau.

| Mã | Bám đúng ý và rõ | Một phần | Từ chối hoặc thiếu ngữ cảnh |
|---|---|---|---|
| `HV2F457E` | **5/5.** `T00987` dùng ví dụ đời thường để giải thích API. `T00992` sửa lại theo ý người học hỏi chữ viết tắt MCP. `T01230` chỉ ra ca mới và tính biến thiên. `T01385` tóm tắt nội dung ngày học. `T02110` giải thích vai trò của ngữ cảnh khi dự đoán token. | — | — |
| `HV2CCF09` | **4/5.** `T00978` xử lý cả truy xuất lỗi và trí nhớ ngắn hạn. `T00983` giải thích vai trò model khi gọi công cụ. `T01004` hỏi tiếp đúng phần hậu quả của việc hoàn phí. `T01441` xác nhận lập luận và thêm cách chống gửi lặp. | `T01422` xác nhận vai trò của khóa yêu cầu và để ngỏ cách lưu, cách kiểm tra. | — |
| `HVFE6ABE` | **2/5.** `T01433` tách ba bước của RAG. `T01681` giải thích cả điểm giống và giới hạn của phép so sánh Agent Card. | `T00904` giải thích hai tham số, bỏ ngỏ nguyên nhân kết quả lệch tài liệu tham chiếu. `T01707` tính precision và recall của câu trắc nghiệm, còn thiếu cách lập ma trận mà người học hỏi. | `T00833` từ chối vì bài đang mở thiếu ngữ cảnh về hai hiệu ứng, dù câu trước đã nêu tên các hiệu ứng. |
| `HV7136A2` | **4/5.** `T00977` nối bùng nổ tổ hợp với giới hạn xử lý. `T01210` dựa vào ví dụ của người học để hỏi tiếp về tính cụ thể. `T01213` tóm lược cách viết. `T01216` giải thích rule nằm trong system prompt theo nội dung bài. | — | `T01018` hỏi RLHF, AI dựa vào đoạn video đang mở về giới hạn token và không giải thích nội dung được hỏi. |

Tổng cộng **15/20** phản hồi bám đúng ý và rõ, **3/20** trả lời một phần, **2/20** từ chối vì ngữ cảnh. Đây là đánh giá định tính trên 20 phản hồi đã chọn.

## 4. So với số đông và insight

**So với số đông.** Có 47/56 pro user xem hết ít nhất một video (83,9%), so với 150/539 ở hai nhóm còn lại (27,8%). Số video xem hết là chỉ số ngoài quy tắc chia nhóm. Để kiểm lại H1 trong nhóm có cùng ngưỡng nhịp, lấy 191 người đạt ≥4 ngày qua ≥2 tuần. Trong đó, người tự viết cho AI xem hết trung bình **12,9 video (1.199/93)**, còn người không tự viết xem hết **5,2 video (513/98)**. Kết quả là tương quan quan sát được trên cùng kỳ, có thể chịu ảnh hưởng của mức độ học sẵn có. Tỷ lệ dùng AI và viết sổ ở nhóm pro cần đọc cùng định nghĩa nhóm vì hai hành vi này được dùng khi phân nhóm.

1. **Lời hỏi ngược cụ thể tạo cơ hội cho người học giải thích bằng ví dụ của họ.** Ở `HV2CCF09`, `T01004` so sánh hệ quả của tra đơn và hoàn phí sau câu gợi mở của Ducky. Ở `HV7136A2`, `T01210` giải thích thông tin còn thiếu trong một yêu cầu mua đồ, rồi `T01211` thử viết một yêu cầu cụ thể. Trên toàn bộ kỳ, 25/56 pro user có trả lời bạn học AI, và hành vi này cũng có ở 16/539 người còn lại. Các ví dụ cho thấy cách đặt câu gợi mở có thể thử với người học khác.
2. **Người học có thể nêu câu hỏi đúng chủ đề mà phản hồi vẫn bám nhầm ngữ cảnh.** Ở `HVFE6ABE`, `T01707` hỏi cách tính confusion matrix nhưng AI tiếp tục đáp câu trắc nghiệm của lượt trước. Ở `HV7136A2`, `T01018` hỏi về RLHF nhưng AI lấy đoạn liên quan đến giới hạn token làm căn cứ và dừng lại. Cả hai đều là câu tự viết. Phần chấm 20 câu cho thấy kiểu lỗi này tồn tại ở nhiều người trong mẫu, còn tần suất ở hai nhóm còn lại chưa đo.

**Đề xuất cho sản phẩm.** Thử thí điểm một câu hỏi ngược tại điểm khó của bài. Ducky yêu cầu người học nêu lý do hoặc ví dụ, Snoop phản hồi dựa trên đoạn bài liên quan đến câu hỏi. Khi ngữ cảnh thiếu, cho người học xác nhận ý đang hỏi hoặc chuyển đến đoạn phù hợp.

**Sự kiện còn thiếu.** Ghi `concept_check_submitted` cho một câu kiểm tra hiểu ý độc lập, có `ma_hv`, `ngay_hoc`, mã ý, kết quả chấm, `phase` (trước/sau tương tác), thời điểm nộp và giờ bắt đầu buổi lớp thực tế. Dùng kết quả trước buổi lớp để so mức hiểu giữa các nhóm trong thử nghiệm.

## Trả lời sếp

**Chưa đủ chứng cứ** để kết luận Preclass giúp người học hiểu bài trước buổi lớp. Mức sử dụng và hành vi quan sát được đủ để thử nghiệm tiếp tính năng AI ở phạm vi hẹp.

| Con số chứng minh | Định nghĩa | Mẫu số |
|---|---|---|
| **13,5%** | Lần đầu mở bài diễn ra trước ngày có nhiều người mở bài lần đầu nhất trong nhóm lớp. Đây là mốc ước tính trong log. | 272/2.018 cặp người × bài, chỉ xét bài có ≥10 người mở trong nhóm lớp. |
| **29,9%** | Người hoạt động có ≥1 tin tự viết gửi AI, bỏ tin mẫu nút. | 178/595 người hoạt động từ 07/10 đến 30/11. |
| **12,9 so với 5,2 video/người** | Số video xem hết trung bình trong nhóm đạt cùng ngưỡng nhịp, chia theo việc có tự viết cho AI. | 1.199 video trên 93 người có tự viết, và 513 video trên 98 người không tự viết. |

**Đề xuất.** Thử câu hỏi ngược kèm phản hồi theo đúng đoạn bài ở một nửa số buổi học được phân ngẫu nhiên. So kết quả câu kiểm tra hiểu ý của hai nhóm trước khi quyết định mở rộng.

**Tracking còn thiếu.** Sự kiện nộp câu kiểm tra hiểu ý có kết quả chấm và giờ lớp thực tế để xác định phần hiểu bài xảy ra trước buổi học.
