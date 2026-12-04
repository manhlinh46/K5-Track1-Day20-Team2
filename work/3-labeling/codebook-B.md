# Bộ nhãn B · Người học cần gì khi nhắn AI

Mẫu khảo sát gồm 50 tin lấy từ file 05 sau khi bỏ `dev` và `labcoach-k3`, giữ `(không ghi)`. Loại 30 mã trên phiếu gắn tay, sắp xếp phần còn lại theo `ma_tin` rồi lấy mẫu không hoàn lại với `random.Random(20)`. Mô hình cục bộ rà câu hỏi và ngữ cảnh trong mẫu để áp dụng bảy nhóm nhu cầu dưới đây. Các mã minh hoạ được ghi riêng, không trích lời người học vào tài liệu.

| Nhãn | Định nghĩa (1 câu) | Ví dụ 1 (mã tin) | Ví dụ 2 (mã tin) | Dễ nhầm với nhãn nào, phân biệt thế nào |
|---|---|---|---|---|
| `hieu_khai_niem` | Cần giải thích, phân biệt hoặc hiểu cơ chế của một ý trong bài hoặc một khái niệm liên quan. | `T01844` | `T01824` | Với `ap_dung`, người học yêu cầu các bước triển khai hoặc giải quyết một tình huống cụ thể. |
| `ap_dung` | Cần dùng kỹ thuật vào tình huống cụ thể, như chọn công cụ, viết mã, triển khai hoặc sửa lỗi. | `T01314` | `T00442` | Với `giai_bai`, yêu cầu nhắc đến nhiệm vụ hoặc đáp án cụ thể do khoá học giao. |
| `giai_bai` | Cần giải một câu hỏi kiểm tra, bài tập hay mini lab hoặc hiểu vì sao đáp án bị chấm sai. | `T00759` | `T01496` | Với `phan_hoi_y`, người học muốn trao đổi về cách nghĩ trong cuộc thảo luận và không hỏi đáp án bài giao. |
| `dinh_huong_lop` | Cần tìm thông tin về lộ trình học, lịch lớp, tài liệu, đăng nhập hoặc thao tác trong khoá học. | `T01385` | `T01765` | Với `hieu_khai_niem`, đích của tin là hiểu nội dung chuyên môn. |
| `phan_hoi_y` | Muốn trả lời lời gợi mở của bạn học AI hoặc kiểm tra và trao đổi về cách mình lập luận. | `T01001` | `T01003` | Với `hieu_khai_niem`, người học yêu cầu AI giải thích một khái niệm. Với `phan_hoi_y`, AI phản hồi một ý người học đưa ra. |
| `doi_thoai` | Muốn chào, xác nhận, tán gẫu hoặc điều chỉnh tương tác với AI, không có yêu cầu học cụ thể trong tin. | `T00487` | `T00598` | Với `khac`, nội dung không đủ để nhận biết mục đích, kể cả mục đích xã hội hay điều khiển hội thoại. |
| `khac` | Tin không đủ thông tin để xác định một trong sáu mục đích trên. | `T00429` | `T00279` | Với `doi_thoai`, vẫn nhận diện được hành động chào, xác nhận hoặc yêu cầu về cách AI tương tác. |

Ưu tiên mục đích cụ thể nhất trong tin. Nếu người học hỏi vì sao mình chọn sai hoặc hỏi về đáp án của bài giao, gắn `giai_bai` dù câu được gửi bằng nút. Nếu chỉ nhờ giải thích chữ trên slide, xét chính nội dung đó để phân biệt `hieu_khai_niem` và `ap_dung`. Tên nhãn B phản ánh nhu cầu qua nội dung và ngữ cảnh.

Mẫu 50 có 23 tin hiểu khái niệm, 3 áp dụng, 5 giải bài, 1 định hướng lớp, 9 phản hồi ý, 4 đối thoại và **5 tin `khac` (10,0%)**. Trước khi thêm luật phân xử cho các trường hợp có tín hiệu từ vựng rõ, `khac` chiếm 8/50. Khi áp dụng cho 300 tin báo cáo, nhãn này chiếm **67/300 (22,3%)**. Mục tiêu dưới 10% chưa đạt. Giữ `khac` cho những tin thiếu dấu hiệu để tránh khẳng định mục đích không quan sát được.

Đối chiếu hai trục nhãn trên cùng 300 tin cho thấy **58/67 tin `khac`** được model xếp `coc_loc` hoặc `ngoai_bai` ở trục A. Trong 173 tin thuộc năm nhãn A còn lại, tỷ lệ `khac` là **9/173 (5,2%)**. Đây là số kiểm theo phân bố nhãn của model. Mẫu đầy đủ vẫn là mẫu số để kiểm mục tiêu phủ của bộ B. [Phân bố nhãn](agreement.md)

Mỗi nhóm chính gợi ra một hướng cải thiện sản phẩm. Giải thích ngắn và ví dụ minh họa phục vụ nhóm hiểu khái niệm. Mẫu triển khai phục vụ áp dụng. Gợi ý theo từng bước phục vụ giải bài. Chỉ dẫn lớp tập trung phục vụ định hướng. Phản hồi có tiêu chí phục vụ trao đổi ý. Công cụ điều chỉnh cuộc trò chuyện phục vụ nhu cầu đối thoại.
