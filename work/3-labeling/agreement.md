# Độ khớp (Chặng 3)

## Kết quả trên phiếu 30 tin

| So sánh | Khớp | % |
|---|---|---|
| Hai cột của người gắn nhãn trước khi chốt | 8/30 | 26,7% |
| Model V1 với nhãn chốt trên 30 tin | 16/30 | 53,3% |
| Model V1 với nhãn chốt trên 15 tin sau của phiếu cũ | 8/15 | 53,3% |
| Model V2 với nhãn chốt trên cùng 15 tin sau của phiếu cũ | 7/15 | 46,7% |

Nhóm xác nhận hai thành viên đã tự gắn cho cả 30 tin và điền đủ nhãn chốt. Bản hiện tại trùng **30/30** và **29/30** với hai lượt điền thử bằng AI tương ứng. Có **16/22** ghi chú bất đồng cần thành viên rà lại. Tỷ lệ 8/30 tính được từ hai cột đã lưu. [Bản xuất chỉ có mã tin và nhãn](hand-labels.csv)

Đối chiếu dự đoán đã lưu của EmbeddingGemma 2 với nhãn chốt theo `ma_tin`. V2 được viết trước khi có nhãn chốt và có tham khảo bất đồng AI trên cả phiếu. Vì vậy, kết quả trên 15 tin cuối thuộc lần đối chiếu cũ. Dùng mẫu mới bên dưới để kiểm hai phiên bản trên dữ liệu chưa tham khảo khi sửa. [Script gắn nhãn](../analysis/stage3_labeling.py)

## Bảng nhầm lẫn V1 trên 30 tin

Hàng là nhãn chốt, cột là nhãn model. Đường chéo có 16 tin khớp.

| Nhãn chốt ↓ / V1 → | `coc_loc` | `ngoai_bai` | `bam_nut` | `dap_ngan` | `tu_hoi` | `hoi_sau` | `neu_y_rieng` | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `coc_loc` | **7** | 2 | 0 | 0 | 2 | 0 | 0 | 11 |
| `ngoai_bai` | 1 | **1** | 0 | 0 | 0 | 0 | 0 | 2 |
| `bam_nut` | 0 | 0 | **5** | 0 | 0 | 0 | 0 | 5 |
| `dap_ngan` | 0 | 0 | 0 | **1** | 0 | 0 | 0 | 1 |
| `tu_hoi` | 5 | 0 | 0 | 0 | **1** | 2 | 0 | 8 |
| `hoi_sau` | 0 | 0 | 0 | 0 | 0 | **1** | 0 | 1 |
| `neu_y_rieng` | 0 | 0 | 0 | 0 | 1 | 1 | **0** | 2 |
| **Tổng** | 13 | 3 | 5 | 1 | 4 | 4 | 0 | **30** |

Sai khác phổ biến nhất là **5/8 tin `tu_hoi` bị V1 gắn `coc_loc`**. V1 nhận diện đủ 5 tin `bam_nut` bằng luật ưu tiên mẫu câu do app điền. Trong 25 tin còn lại, V1 khớp **11/25 (44,0%)**.

## Ba tin V1 lệch nhãn chốt trong 15 tin đầu

| Mã tin | Nhãn chốt | V1 | V2 | Khả năng gây nhầm |
|---|---|---|---|---|
| `T00288` | `tu_hoi` | `coc_loc` | `coc_loc` | Tin ngắn và nhắc lại phần lớn nội dung lượt trước. Kiểu hỏi này thiếu dấu hiệu nghi vấn rõ mà V2 dùng để bỏ `coc_loc`. Nếu học viên hỏi lại gần nguyên ý cũ, luật 3 xếp vào `tu_hoi`. |
| `T00858` | `ngoai_bai` | `coc_loc` | `dap_ngan` | Tin có lời AI đang được trả lời. V2 tăng điểm `dap_ngan` vì có dạng trả lời và thiếu dấu hiệu hỏi hoặc lập luận. Cả hai phiên bản dễ bỏ qua mục đích ngoài việc học mà nhãn chốt dựa vào. |
| `T00863` | `tu_hoi` | `hoi_sau` | `tu_hoi` | Ngữ cảnh là một lượt trả lời nên V1 dễ coi đây là câu hỏi nối tiếp. Luật 3 yêu cầu đi sâu vào đúng ý vừa trao đổi. V2 đổi sang `tu_hoi` khi thiếu dấu hiệu nối ý mà quy tắc nhận diện được. |

Tin `T00186` chứa lời dò hoặc yêu cầu can thiệp vào chỉ dẫn của AI. Cả V1 và V2 trả `ngoai_bai`, khớp nhãn chốt. Quy trình mã hóa văn bản đầu vào và chỉ xuất một trong bảy nhãn đã định nghĩa.

### So hai phiên bản trên phiếu 30 tin

| Phần phiếu | V1 và V2 ra cùng nhãn | Đổi nhãn |
|---|---:|---:|
| Tin 1–15 · rà luật | 12/15 | 3/15 |
| Tin 16–30 · đối chiếu trên phiếu cũ | 9/15 | 6/15 |

| Mã tin ở phần rà luật | V1 | V2 | Luật tác động đến kết quả |
|---|---|---|---|
| `T00106` | `coc_loc` | `tu_hoi` | Dấu hiệu câu hỏi khiến V2 loại `coc_loc`, dù tin ngắn. |
| `T00858` | `coc_loc` | `dap_ngan` | Tin có lời AI đang được trả lời. V2 tăng ưu tiên đáp ngắn khi không có dấu hiệu câu hỏi hay lý do. Chủ đề của câu trả lời vẫn cần người gắn tay xác nhận. |
| `T00863` | `hoi_sau` | `tu_hoi` | V2 yêu cầu thêm dấu hiệu nối tiếp đúng ý. Quy tắc này có thể bỏ sót nối ý không có từ nối, nên cần đối chiếu ngữ cảnh. |

Trên 15 tin sau, V2 khớp ít hơn V1 một tin, giảm 6,7 điểm phần trăm. V2 sửa được `T01080` từ `hoi_sau` sang `neu_y_rieng`, đồng thời đổi `T01376` và `T01544` từ nhãn chốt `coc_loc` sang `tu_hoi`. Những lần đổi còn lại không làm thay đổi số khớp. Kết quả cho thấy luật loại `coc_loc` khi phát hiện dấu hiệu câu hỏi có thể quá rộng. Mẫu 300 tin và biểu đồ dùng V2, nên cần đọc phân bố nhãn cùng kết quả đánh giá này. [Hai phiên bản prompt](prompt.md)

## Kiểm độc lập trên 15 tin mới

Giữ nguyên V1 và V2. Mẫu mới lấy ngẫu nhiên với seed 314 từ chat đã lọc. Loại các mã thuộc phiếu 30, mẫu khảo sát 50 và mẫu báo cáo 300, đồng thời loại người có tin trên phiếu 30 và bốn hồ sơ đã đọc ở Chặng 4. Dự đoán của hai phiên bản được lưu riêng trước khi hai thành viên gắn nhãn. [Script chuẩn bị và chấm](../analysis/stage3_holdout.py)

Mỗi người điền cột `nhan_A` trong phiếu riêng ở thư mục cục bộ `.preclass-local/`. Hai người đọc cùng bộ nhãn A, gắn riêng và chỉ mở kết quả của nhau sau khi điền xong. Ghi nhãn chốt và lý do của các mã bất đồng trong `kiem-doc-lap-chot.csv`. Sau đó chạy `python -B -X utf8 work/analysis/stage3_holdout.py` từ thư mục gốc để tính độ khớp. **Kết quả mới đang chờ hai cột nhãn và phần chốt của nhóm.** Phiếu có lời người học lưu cục bộ. Bản nộp chỉ dùng mã tin, nhãn và số tổng hợp.

## Phân bố nhãn trên toàn bộ (hoặc mẫu)

Model v2 đã gắn hai nhãn cho **300 tin** thuộc mẫu ngẫu nhiên sau lọc. Đơn vị của các tỷ lệ bên dưới là tin. Mẫu lấy từ 2.079 tin của 297 người trong toàn bản xuất sau lọc và loại riêng các mã thuộc phiếu 30 và mẫu khảo sát 50 khỏi tập lấy mẫu báo cáo. [CSV 300 tin](labels.csv)

| Nhãn A | Số tin | % mẫu | Nhãn B | Số tin | % mẫu |
|---|---:|---:|---|---:|---:|
| `coc_loc` | 86 | 28,7% | `hieu_khai_niem` | 82 | 27,3% |
| `ngoai_bai` | 41 | 13,7% | `ap_dung` | 11 | 3,7% |
| `bam_nut` | 70 | 23,3% | `giai_bai` | 27 | 9,0% |
| `dap_ngan` | 58 | 19,3% | `dinh_huong_lop` | 6 | 2,0% |
| `tu_hoi` | 42 | 14,0% | `phan_hoi_y` | 76 | 25,3% |
| `hoi_sau` | 1 | 0,3% | `doi_thoai` | 31 | 10,3% |
| `neu_y_rieng` | 2 | 0,7% | `khac` | 67 | 22,3% |

- **Mức chủ động.** Có **45/300 tin (15,0%)** thuộc `tu_hoi`, `hoi_sau` hoặc `neu_y_rieng`. Trong đó chỉ **3/300 tin (1,0%)** mang nhãn hỏi sâu hoặc nêu ý riêng. Đây là số nhãn từ model trên mẫu tin, với luật V2 yêu cầu dấu hiệu nối ý hoặc lập luận rõ ràng.
- **Nhu cầu.** Hiểu khái niệm có **82 tin (27,3%)**, trao đổi hoặc kiểm tra ý có **76 tin (25,3%)**. Còn **67/300 tin (22,3%)** vào `khac`. Trong 67 tin này, 58 tin được model gắn `coc_loc` hoặc `ngoai_bai` ở trục A. Trong nhóm 173 tin thuộc năm nhãn A còn lại, có **9 tin (5,2%)** mang nhãn B `khac`. Tỷ lệ trên toàn mẫu vẫn là 22,3%.
- **Liên hệ H1.** Nhãn A giúp kiểm tra phần giả thuyết “gửi tin tự viết” đại diện cho chủ động học đến đâu. Muốn so retention hoặc số video xem hết theo độ sâu chat, cần gắn nhãn toàn bộ tin trong khoảng dùng để so và xác định thời điểm nhắn trước kỳ theo dõi. Mẫu 300 tin phục vụ phân bố theo tin. H2 về độ dài video và H3 về Sổ hiểu bài tiếp tục dựa trên nguồn của Chặng 2.
- **Dashboard.** Phần Trợ giảng AI thêm biểu đồ phân bố nhãn A trên 300 tin. Thẻ “Dùng trợ giảng AI (tự viết)” vẫn tính trên 595 người của Chặng 2. Bộ đếm của thẻ bỏ tin do nút sinh và vẫn tính tin cộc lốc khi chúng không khớp mẫu nút. [Dashboard](../dashboard/dashboard.html)

## Đối chiếu hai lượt AI độc lập trên 30 tin

Hai lượt dùng cùng 30 mã tin và bảy nhãn A. Mỗi lượt chạy cục bộ và chỉ nhận nội dung tin cùng ngữ cảnh có sẵn trên phiếu. Hai quy trình dùng chung luật nhận diện câu do app điền hoặc câu chép nguyên lời AI, và xuất nhãn vào hai tệp riêng trước khi ghép theo `ma_tin`.

- **AI A** dùng Qwen2.5-0.5B-Instruct, bản lượng tử GGUF Q4_0. Mô hình trả tên nhãn trực tiếp cho 22 tin ngoài mẫu bấm nút. Với ba tin `T00106`, `T01544` và `T01068`, đầu ra trực tiếp thiếu một nhãn rõ ràng, nên dùng kết quả từ lượt chấm giới hạn trong bảy nhãn của Qwen. [Mô hình Qwen](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF)
- **AI B** dùng EmbeddingGemma 2 để so độ tương đồng với các ví dụ tự tạo theo từng nhãn trong codebook. Điểm so sánh kết hợp 75% từ tin hiện tại và 25% từ tin cùng ngữ cảnh.

| Chỉ số | Kết quả |
|---|---:|
| Khớp chính xác | **9/30 (30,0%)** |
| Lệch | **21/30 (70,0%)** |
| Cohen’s κ | **0,195** |
| Khớp khi bỏ 5 tin cùng được gán `bam_nut` theo luật chung | **4/25 (16,0%)** |

Cohen’s κ hiệu chỉnh độ khớp theo mức đồng thuận kỳ vọng từ phân bố nhãn của hai lượt, là 13,0% trong mẫu này.

Hàng là nhãn AI A, cột là nhãn AI B. Các ô trên đường chéo là số tin khớp.

| AI A ↓ / AI B → | `coc_loc` | `ngoai_bai` | `bam_nut` | `dap_ngan` | `tu_hoi` | `hoi_sau` | `neu_y_rieng` | Tổng A |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `coc_loc` | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 3 |
| `ngoai_bai` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `bam_nut` | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 5 |
| `dap_ngan` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `tu_hoi` | 14 | 2 | 0 | 1 | 2 | 2 | 1 | 22 |
| `hoi_sau` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `neu_y_rieng` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Tổng B** | 16 | 2 | 5 | 1 | 2 | 2 | 2 | **30** |

Bất đồng lớn nhất là **14 tin** được AI A gắn `tu_hoi` và AI B gắn `coc_loc`. AI A dùng `tu_hoi` cho 22 tin, còn AI B dùng `coc_loc` cho 16 tin. Hai cặp lệch tiếp theo là `tu_hoi` với `ngoai_bai` và `tu_hoi` với `hoi_sau`, mỗi cặp có 2 tin. Khi rà lại codebook, các nhóm này cần xác định tin có câu hỏi phục vụ việc học hay chỉ xác nhận, chào hỏi hoặc tán gẫu. Để gắn `hoi_sau`, cần xác định câu hỏi nối đúng ý của lượt trước.

### Danh sách 22 tin lệch trên phiếu

Mã tin dưới đây dùng để đối chiếu nhãn chốt với ngữ cảnh và luật phân xử. Hai cột trong bảng lấy từ bản xuất của phiếu đã điền. Bản phiếu kèm ghi chú được giữ cục bộ ở `.preclass-local/phieu-30-tin-da-dien.csv`. Các số luật dẫn tới [bộ nhãn A](codebook-A.md#lu%E1%BA%ADt-ph%C3%A2n-x%E1%BB%AD).

Codex soạn ghi chú dựa trên nhãn chốt đã có và dấu hiệu quan sát được trong phiếu. Có **16/22 ghi chú** đánh dấu “Cần rà” vì dấu hiệu hiện có chưa đủ để xác nhận nhãn chốt theo codebook.

| `nhan_nguoi_1` | `nhan_nguoi_2` | Số | Mã tin | Xem khi phân xử |
|---|---|---:|---|---|
| `tu_hoi` | `coc_loc` | 15 | `T00288`, `T00370`, `T00399`, `T02140`, `T00866`, `T00404`, `T00911`, `T01432`, `T00852`, `T01097`, `T01301`, `T00350`, `T01376`, `T00421`, `T02188` | Luật 5 và 6. Xác định tin có câu hỏi học rõ nghĩa hay là lời chào, xác nhận hoặc mẩu câu mơ hồ. |
    | `tu_hoi` | `ngoai_bai` | 2 | `T00186`, `T00858` | Luật 6 và 9. Xác định mục đích học hay tán gẫu, điều khiển cuộc trò chuyện hoặc dò hệ thống. |
| `tu_hoi` | `hoi_sau` | 2 | `T01993`, `T00975` | Luật 3. Đọc ý vừa được trả lời rồi xem câu sau đào sâu ý đó, mở ý mới hay lặp câu hỏi. |
| `tu_hoi` | `dap_ngan` | 1 | `T01075` | Luật 7, 8 và 11. Xem học viên đặt câu hỏi mới hay đang trả lời câu AI vừa hỏi. |
| `coc_loc` | `neu_y_rieng` | 1 | `T01068` | Luật 6 và 8. Tìm lý do, ví dụ, so sánh hoặc phản biện do học viên đưa ra. |
| `tu_hoi` | `neu_y_rieng` | 1 | `T01080` | Luật 2 và 8. Nếu tin vừa hỏi vừa nêu ý, kiểm tra phần ý có lập luận thực sự. |

Kết quả nhạy với cách lấy nhãn của Qwen. Lượt thử giới hạn Qwen chọn trực tiếp trong bảy mã cho cả 30 tin khớp **21/30** với AI B, đồng thời gắn 25 tin là `coc_loc`. Bảng trên dùng lượt trả tên nhãn trực tiếp làm kết quả chính, cùng quy tắc dự phòng đã nêu. Tỷ lệ khớp và κ mô tả hai quy trình AI này trên mẫu 30 tin. [CSV đối chiếu](ai-annotator-comparison.csv)
