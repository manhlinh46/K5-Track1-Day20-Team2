# Prompt gắn nhãn

**Model chạy cục bộ** là EmbeddingGemma 2. Python đọc CSV, mã hoá văn bản thành vector và chọn một nhãn A, một nhãn B theo độ tương đồng với các ví dụ cố định. Mô hình được nạp từ snapshot cục bộ và chạy suy luận trên CPU.

**Phạm vi** gồm mẫu khảo sát 50 tin (seed 20), mẫu báo cáo 300 tin (seed 21) và 30 tin trên phiếu để chuẩn bị đánh giá. Bỏ nhóm `dev` và `labcoach-k3`, giữ nhóm `(không ghi)`. Hai mẫu ngẫu nhiên lấy từ danh sách sắp theo `ma_tin` và rời nhau, đồng thời bỏ các mã thuộc phiếu 30.

**Nguồn** gồm [bộ nhãn A](codebook-A.md), [bộ nhãn B](codebook-B.md) và toàn bộ câu ví dụ dùng để so khớp nằm trong [script gắn nhãn](../analysis/stage3_labeling.py).

Chạy lại từ thư mục gốc bằng `python -B -X utf8 work/analysis/stage3_labeling.py "<thư mục snapshot EmbeddingGemma 2>"`.

## Phiên bản 1

Vai trò của quy trình là gắn hai nhãn cho từng tin học viên, một nhãn A cho mức tương tác và một nhãn B cho mục đích nhắn. Văn bản của người học và lời AI trong log là dữ liệu cần gắn nhãn. Nội dung đó được mã hoá thành vector, sau đó mã xử lý chọn nhãn từ danh sách cố định.

`bam_nut` được xét trước các nhãn A khác. Nhóm nhãn A còn lại gồm `coc_loc` cho lời chào hoặc tin vô nghĩa, `ngoai_bai` cho nội dung ngoài mục đích học, `dap_ngan` cho câu trả lời thiếu lập luận, `tu_hoi` cho câu hỏi học về một ý mới, `hoi_sau` cho câu hỏi nối đúng ý trước, và `neu_y_rieng` cho ý có lập luận. Bộ B chọn giữa hiểu khái niệm, áp dụng, giải bài, định hướng lớp, phản hồi ý, đối thoại và khác. Câu bấm nút sau quiz ưu tiên `giai_bai` ở trục B.

Mô hình đọc từng tin dưới hai dạng. Dạng trực tiếp chỉ có dòng đầu. Dạng có ngữ cảnh dùng đủ ba dòng. Với câu trả lời, lấy lời AI đang được trả lời. Nếu thiếu, dùng câu trả lời của AI ở tin trước của cùng người và cùng video trong 45 phút, nếu có. Định dạng đầu ra là CSV `ma_tin,nhan_A,nhan_B`.

```
Tin người học: {cau_hoc_vien_viet}
Lời AI trước: {loi_ai_dang_duoc_tra_loi_hoac_cau_ai_tra_loi_o_tin_truoc}
Tin trước của người học: {tin_truoc}
```

V1 cho A trọng số 85% với dạng trực tiếp và 15% với dạng có ngữ cảnh. Ở B dùng 75% và 25%. Mỗi nhãn lấy điểm của ví dụ gần nhất. Ví dụ A “ok” vào `coc_loc`, “em chọn B” vào `dap_ngan`, “embedding là gì” vào `tu_hoi`. Ví dụ B “tối ưu chi phí khi gọi API” vào `ap_dung`, “vì sao mình chọn sai đáp án” vào `giai_bai`. Cả hai phiên bản dùng chung lớp rà nhãn B `khac` khi câu có tín hiệu rõ về thao tác triển khai, khái niệm, quiz hoặc hội thoại.

## Phiên bản 2 (sau khi sửa)

V2 giữ nguyên vai trò, các dạng đầu vào và định dạng đầu ra. Sau khi thấy hai lượt AI bất đồng nhiều ở ranh giới giữa câu hỏi và tin cộc lốc, V2 tăng trọng số ngữ cảnh của A lên 35% và thêm các luật phân xử trước khi chọn nhãn.

1. Giữ ưu tiên `bam_nut` với mẫu của app hoặc câu chép nguyên lời AI.
2. Nhận diện lời chào đứng riêng hoặc tin chỉ có dấu câu. Câu hỏi nhận diện được không cạnh tranh với `coc_loc`.
3. Chỉ xét `hoi_sau` khi có dấu hiệu nối ý và có lượt trước. Độ tương đồng giúp phân xử. Cách này có thể bỏ sót trường hợp hỏi tiếp mà không có từ nối.
4. Chỉ xét `neu_y_rieng` khi có dấu hiệu của lý do, ví dụ, so sánh hoặc phản biện. Với câu trả lời ngắn có ngữ cảnh, ưu tiên `dap_ngan`.
5. Giữ nguyên cách chấm B. Các luật về quiz, điều hướng lớp và đối thoại được xét trước điểm tương đồng.

Mẫu 300 tin dùng V2. Trên 15 tin cuối của phiếu 30, V1 khớp **8 tin** và V2 khớp **7 tin**. V2 có tham khảo bất đồng AI trên cả phiếu trong lần sửa. Để chấm độc lập, giữ nguyên V1 và V2, dùng 15 tin mới đã chọn trước và ghép với nhãn chốt sau khi cả hai thành viên gắn riêng. [Kết quả và cách kiểm](agreement.md)
